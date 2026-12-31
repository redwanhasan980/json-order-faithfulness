#!/bin/bash
# Serve one model for the Phase 2 conflict-QA runs from the SchemaTax-Phase1 WSL distribution.
#
#   wsl -d SchemaTax-Phase1 -- bash /mnt/c/json-order-faithfulness/scripts/serve_vllm.sh Qwen3-1.7B 0.75 [port] [flags]
#
# Optional comma-separated flags: "invariant" sets VLLM_BATCH_INVARIANT=1, so greedy outputs do not depend
# on which other requests share a batch; "compact" stops XGrammar from allowing free whitespace inside
# constrained JSON; "fp8" quantises BF16 weights to FP8 while loading (vLLM online FP8, one layer at a
# time), for Llama-3.1-8B, whose BF16 weights fill the 16 GB GPU; "textonly" disables image inputs for
# multimodal checkpoints such as Gemma-3-4B (--language-model-only). vLLM 0.29.0 reads the whitespace setting only from the server configuration, not from
# individual requests.
#
# Same runtime as Phase 1 (vLLM 0.29.0, BF16, CUDA 13.2 toolkit for FlashInfer), with the structured-output
# backend set explicitly to XGrammar. Writes the package versions and server arguments to
# phase2/records/server-<model>.json, which the runner checks, and the server log beside it.
set -euo pipefail
phase1='/mnt/k/My Work/Json-Field-Order/phase1'
phase2='/mnt/k/My Work/Json-Field-Order/phase2'
model="$1"
memory="$2"
port="${3:-8129}"
mode="${4:-default}"
max_len=8192

export CUDA_HOME=/opt/schematax/cuda132/nvidia/cu13
export PATH="/usr/lib/wsl/lib:$CUDA_HOME/bin:/opt/schematax/server/bin:$PATH"
export MAX_JOBS=2
export LIBRARY_PATH="/usr/lib/wsl/lib${LIBRARY_PATH:+:$LIBRARY_PATH}"
export VLLM_CACHE_ROOT=/opt/schematax/vllm-cache
export HF_HUB_OFFLINE=1
export VLLM_WSL2_ENABLE_PIN_MEMORY=1
# Enables /reset_prefix_cache so the throughput benchmark can time both schemas from a cold cache.
export VLLM_SERVER_DEV_MODE=1
case ",$mode," in *,invariant,*) export VLLM_BATCH_INVARIANT=1 ;; *) export VLLM_BATCH_INVARIANT=0 ;; esac
case ",$mode," in *,compact,*) compact=true ;; *) compact=false ;; esac
quant=()
case ",$mode," in *,fp8,*) quant=(--quantization fp8) ;; esac
case ",$mode," in *,textonly,*) quant+=(--language-model-only) ;; esac

model_dir="$phase2/models/$model"
[ -f "$model_dir/config.json" ] || model_dir="$phase1/models/$model"
test -f "$model_dir/config.json"
mkdir -p "$phase2/records"
log="$phase2/records/vllm-$model.log"

args=(serve "$model_dir" --host 127.0.0.1 --port "$port" --served-model-name local
      --dtype bfloat16 --max-model-len "$max_len" --gpu-memory-utilization "$memory"
      --structured-outputs-config "{\"backend\": \"xgrammar\", \"disable_any_whitespace\": $compact}" --seed 0
      "${quant[@]}")

/opt/schematax/server/bin/python - "$phase2/records/server-$model.json" "$model_dir" "${args[@]}" <<'PY'
import importlib.metadata as md, json, os, platform, sys
path, model_dir, *args = sys.argv[1:]
info = {name: md.version(name) for name in ("vllm", "xgrammar", "torch", "transformers", "flashinfer-python")}
info.update(model_dir=model_dir, structured_backend="xgrammar", args=args, kernel=platform.release(),
            batch_invariant=os.environ["VLLM_BATCH_INVARIANT"] == "1", compact_json='"disable_any_whitespace": true' in " ".join(args))
open(path, "w").write(json.dumps(info, indent=2) + "\n")
PY
printf '%s\n' "$$" > "$phase2/records/vllm-$model.pid"
exec >>"$log" 2>&1
echo "=== $(date -Is) starting $model_dir with memory $memory, batch invariant $VLLM_BATCH_INVARIANT, compact JSON $compact"
exec /opt/schematax/server/bin/vllm "${args[@]}"
