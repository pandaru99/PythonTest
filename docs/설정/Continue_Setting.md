# Continue 세팅

## 1. Ollama Model

NAME                       ID              SIZE      MODIFIED
nomic-embed-text:latest    0a109f422b47    274 MB    3 weeks ago
qwen2.5-coder:1.5b         d7372fd82851    986 MB    3 weeks ago
llama3.1:8b                46e0c10c039e    4.9 GB    3 weeks ago
gemma4:12b                 4eb23ef187e2    7.6 GB    3 weeks ago
qwen3.6:latest             07d35212591f    23 GB     3 weeks ago
qwen2.5-coder:7b           dae161e27b0e    4.7 GB    3 weeks ago

## 2. Ollama Model
name: My Local Setup
version: 0.0.1
schema: v1

models:
``` yaml
  # ── Chat & Edit (메인으로 사용할 모델) ──
  - name: Qwen2.5-Coder 7B
    provider: ollama
    model: qwen2.5-coder:7b
    apiBase: http://localhost:11434
    roles:
      - chat
      - edit
      - apply
    defaultCompletionOptions:
      temperature: 0.2
      contextLength: 32768

  - name: Llama 3.1 8B
    provider: ollama
    model: llama3.1:8b
    apiBase: http://localhost:11434
    roles:
      - chat
    defaultCompletionOptions:
      temperature: 0.7
      contextLength: 32768

  - name: Gemma4 12B
    provider: ollama
    model: gemma4:12b
    apiBase: http://localhost:11434
    roles:
      - chat

  # ── Autocomplete (Tab 자동완성용 - 빠르게) ──
  - name: Qwen2.5-Coder 1.5B (Autocomplete)
    provider: ollama
    model: qwen2.5-coder:1.5b
    apiBase: http://localhost:11434
    roles:
      - autocomplete
    autocompleteOptions:
      debounceDelay: 180
      maxPromptTokens: 1024

# ── Embeddings (코드베이스 검색용) ──
embeddingsProvider:
  provider: ollama
  model: nomic-embed-text
  apiBase: http://localhost:11434

# 선택 사항 (더 편리하게 사용하고 싶다면 추가)
contextProviders:
  - name: code
  - name: docs
  - name: terminal
  - name: diff
```


저사양 PC(메모리 8GB 미만, 내장그래픽 또는 구형 CPU)에서 Ollama + VSCode 조합을 안정적으로 돌리기 위해서는 **모델 크기를 극도로 줄이고, 시스템 리소스 충돌을 방지하는 설정**이 필수적입니다. 아래에 즉시 적용 가능한 최적의 조합과 설정 가이드를 정리했습니다.

---
### ✅ 1. 저사양용 추천 모델 (매개변수 / RAM 기준)
| 모델 | 파라미터 | 예상 RAM 사용량 | 용도 |
|------|----------|----------------|------|
| `qwen2.5:1.5b-coder` | 1.5B | ~2.5 GB | 코드 생성/리팩토링 특화, 저사양 최적 |
| `llama3.2:1b-instruct` | 1B | ~2 GB | 경량 대화/주석생성 |
| `phi3.5:mini-instruct` | 3.8B | ~3.5 GB | 균형형 성능 (메모리 8GB 이상 권장) |
| `gemma2:2b` | 2B | ~2.5 GB | 빠른 추론, 문서 요약/코드 매핑 |

📌 **선택 기준**: 시스템 RAM이 8GB 이하라면 `1.5b`급만 사용하세요. `3b` 이상은 스왑 메모리 활용 시 응답 속도가 급격히 떨어집니다.

---
### ⚙️ 2. Ollama 환경 변수 최적화 (반드시 적용)
터미널 또는 시스템 환경 변수에 다음을 추가해 리소스 누수 방지 및 CPU 스케줄링 고정:
```bash
# Linux / WSL2 (.bashrc ~/.zshrc 에 기록)
export OLLAMA_NUM_PARALLEL=1          # 동시 요청 차단
export OLLAMA_MAX_LOADED_MODELS=1     # 한 번에 1개 모델만 메모리에 상주
export OLLAMA_KEEP_ALIVE=2m           # 사용 후 2분 뒤 자동 언로드
export OLLAMA_GPU_LAYERS=0            # 내장그래픽/저사양시 CPU 전용 강제 (안정성 ↑)
export OLLAMA_NUM_THREAD=4            # 물리 코어 수와 동일하게 고정
```
Windows PowerShell 사용 시: `[System.Environment]::SetEnvironmentVariable("OLLAMA_GPU_LAYERS", "0", "User")` 등

⚠️ GPU 레이어는 `ollama serve` 시작 전 반드시 `0`으로 설정하세요. 저사양 시스템에서 VRAM 강제 오프로드는 OOM(메모리 부족)을 유발합니다.

---
### 🔌 3. VSCode 연동 확장 프로그램 & 설정
**추천 확장**: `Continue` (vscode-continue)  
다른 확장(Tabby, Codestral 등)은 메모리 오버헤드가 크거나 로컬 Ollama 지원이 불안정합니다.

1. VSCode Extensions에서 `Continue` 설치 후 활성화
2. 우측 하단 Continue 아이콘 → `⚙️ Configure Continue` 클릭
3. 아래 JSON 구조로 설정 파일(`~/.continue/config.json`) 작성:
```json
{
  "models": [
    {
      "title": "Qwen2.5-1.5B-Coder",
      "provider": "ollama",
      "model": "qwen2.5:1.5b-coder",
      "apiBase": "http://localhost:11434"
    }
  ],
  "tabAutocompleteModel": {
    "title": "Qwen2.5-1.5B-Coder (Fast)",
    "provider": "ollama",
    "model": "qwen2.5:1.5b-coder",
    "apiBase": "http://localhost:11434"
  }
}
```
4. VSCode 재시작 후 `Ctrl+Shift+P` → `Continue: Chat` 실행 시 로컬 모델이 정상 로드되면 완료.

---
### 🖥️ 4. 저사양 시스템 튜닝 (반드시 병행)
| 항목 | 권장 설정 |
|------|-----------|
| **OS** | Linux(Debian/Ubuntu Light) 또는 Windows 10+ WSL2 |
| **가상메모리(Swap)** | RAM의 1.5~2배 고정 (Windows: 시스템속성→고급→가상메모리, Linux: `fallocate -l 16G /swapfile && swapon`) |
| **백그라운드 프로세스** | Chrome/Firefox 탭 1개 이하, Discord/Slack 비활성화, VSCode 확장 최소화 (Pylance/Python만 유지) |
| **디스크** | 모델은 반드시 NVMe(SSD)에 보관. HDD에서 로딩 시 응답 속도 3~5배 지연 |
| **모니터링** `htop` 또는 Windows 작업관리자에서 `ollama.exe` RSS 메모리 확인. 7GB 이상 소모 시 즉시 중단 재설정 필요 |

---
### 🔄 5. 현실적인 사용 전략 (저사양 한계 보상)
- **하이브리드 워크플로우**: 코드 보정/주석 생성은 로컬 `1.5b` 모델로 처리, 복잡한 아키텍처 설계/API 연동은 OpenRouter/Azure API 등 클라우드 LLM로 우회.
- **모델 서빙 분리**: 라즈베리파이/구형 노트북에 Ollama만 설치하고, 현재 PC는 VSCode Continue를 통해 네트워크 추론 (`http://IP:11434`) 받기.
- **대기 시간 관리**: `ollama run qwen2.5:1.5b-coder` 테스트 시 10~15초 이내 응답이 나오지 않으면 모델/설정 변경 필수.

---
### ✅ 적용 체크리스트
- [ ] `qwen2.5:1.5b-coder` 또는 동급 저사양용 모델 풀
- [ ] Ollama 환경 변수 6가지 모두 적용 후 `ollama serve` 재시작
- [ ] Continue 확장 설정에서 `provider: "ollama"` + `apiBase` 확인
- [ ] 시스템 스왑/가상메모리 16GB 이상 확보
- [ ] `OLLAMA_GPU_LAYERS=0` 강제 적용 (GPU 비권장)

저사양에서는 **속도보다 안정성**이 우선입니다. 위 조합으로 기본 보정·주석·간단 생성은 충분히 가능하나, `context window 8k` 이상 사용이나 동시에 여러 파일 참조 시에는 클라우드 API 병행이 필수적입니다. 특정 CPU/RAM 사양을 알려주시면 모델 선택과 스왑 설정을 더 정확히 맞춰드릴 수 있습니다.





저사양 PC(메모리 8GB 미만, 내장그래픽 또는 구형 CPU)에서 Ollama + VSCode 조합을 안정적으로 돌리기 위해서는 **모델 크기를 극도로 줄이고, 시스템 리소스 충돌을 방지하는 설정**이 필수적입니다. 아래에 즉시 적용 가능한 최적의 조합과 설정 가이드를 정리했습니다.

---
### ✅ 1. 저사양용 추천 모델 (매개변수 / RAM 기준)
| 모델 | 파라미터 | 예상 RAM 사용량 | 용도 |
|------|----------|----------------|------|
| `qwen2.5:1.5b-coder` | 1.5B | ~2.5 GB | 코드 생성/리팩토링 특화, 저사양 최적 |
| `llama3.2:1b-instruct` | 1B | ~2 GB | 경량 대화/주석생성 |
| `phi3.5:mini-instruct` | 3.8B | ~3.5 GB | 균형형 성능 (메모리 8GB 이상 권장) |
| `gemma2:2b` | 2B | ~2.5 GB | 빠른 추론, 문서 요약/코드 매핑 |

📌 **선택 기준**: 시스템 RAM이 8GB 이하라면 `1.5b`급만 사용하세요. `3b` 이상은 스왑 메모리 활용 시 응답 속도가 급격히 떨어집니다.

---
### ⚙️ 2. Ollama 환경 변수 최적화 (반드시 적용)
터미널 또는 시스템 환경变量에 다음을 추가해 리소스 누수 방지 및 CPU 스케줄링 고정:
```bash
# Linux / WSL2 (.bashrc ~/.zshrc 에 기록)
export OLLAMA_NUM_PARALLEL=1          # 동시 요청 차단
export OLLAMA_MAX_LOADED_MODELS=1     # 한 번에 1개 모델만 메모리에 상주
export OLLAMA_KEEP_ALIVE=2m           # 사용 후 2분 뒤 자동 언로드
export OLLAMA_GPU_LAYERS=0            # 내장그래픽/저사양시 CPU 전용 강제 (안정성 ↑)
export OLLAMA_NUM_THREAD=4            # 물리 코어 수와 동일하게 고정
```
Windows PowerShell 사용 시: `[System.Environment]::SetEnvironmentVariable("OLLAMA_GPU_LAYERS", "0", "User")` 등

⚠️ GPU 레이어는 `ollama serve` 시작 전 반드시 `0`으로 설정하세요. 저사양 시스템에서 VRAM 강제 오프로드는 OOM(메모리 부족)을 유발합니다.

---
### 🔌 3. VSCode 연동 확장 프로그램 & 설정
**추천 확장**: `Continue` (vscode-continue)  
다른 확장(Tabby, Codestral 등)은 메모리 오버헤드가 크거나 로컬 Ollama 지원이 불안정합니다.

1. VSCode Extensions에서 `Continue` 설치 후 활성화
2. 우측 하단 Continue 아이콘 → `⚙️ Configure Continue` 클릭
3. 아래 JSON 구조로 설정 파일(`~/.continue/config.json`) 작성:
```json
{
  "models": [
    {
      "title": "Qwen2.5-1.5B-Coder",
      "provider": "ollama",
      "model": "qwen2.5:1.5b-coder",
      "apiBase": "http://localhost:11434"
    }
  ],
  "tabAutocompleteModel": {
    "title": "Qwen2.5-1.5B-Coder (Fast)",
    "provider": "ollama",
    "model": "qwen2.5:1.5b-coder",
    "apiBase": "http://localhost:11434"
  }
}
```
4. VSCode 재시작 후 `Ctrl+Shift+P` → `Continue: Chat` 실행 시 로컬 모델이 정상 로드되면 완료.

---
### 🖥️ 5. 저사양 시스템 튜닝 (반드시 병행)
| 항목 | 권장 설정 |
|------|-----------|
| **OS** | Linux(Debian/Ubuntu Light) 또는 Windows 10+ WSL2 |
| **가상메모리(Swap)** | RAM의 1.5~2배 고정 (Windows: 시스템속성→고급→가상메모리, Linux: `fallocate -l 16G /swapfile && swapon`) |
| **백그라운드 프로세스** | Chrome/Firefox 탭 1개 이하, Discord/Slack 비활성화, VSCode 확장 최소화 (Pylance/Python만 유지) |
| **디스크** | 모델은 반드시 NVMe(SSD)에 보관. HDD에서 로딩 시 응답 속도 3~5배 지연 |
| **모니터링** `htop` 또는 Windows 작업관리자에서 `ollama.exe` RSS 메모리 확인. 7GB 이상 소모 시 즉시 중단 재설정 필요 |

---
### 🔄 6. 현실적인 사용 전략 (저사양 한계 보상)
- **하이브리드 워크플로우**: 코드 보정/주석 생성은 로컬 `1.5b` 모델로 처리, 복잡한 아키텍처 설계/API 연동은 OpenRouter/Azure API 등 클라우드 LLM로 우회합니다.



### 추가 방법:

#### 1. 로컬 저장

```bash
# 다운로드 받은 Qwen2.5-1.5B-Coder.tar.gz 파일을 내려받고, 압축 해제합니다.
tar -xzvf Qwen2.5-1.5B-Coder.tar.gz

# 설치할 위치를 설정하고, 모델을 로컬에 복사합니다.
export MODEL_PATH=/path/to/model
cp -r ./Qwen2.5-1.5B-Coder $MODEL_PATH
```

#### 2. AWS Lambda

```python
import boto3

def lambda_handler(event, context):
    s3 = boto3.client('s3')
    
    # S3 버킷 경로
    bucket_name = 'your-bucket-name'
    key = 'Qwen2.5-1.5B-Coder.pth'
    
    # S3 파일下载
    s3.download_file(bucket_name, key, '/tmp/Qwen2.5-1.5B-Coder.pth')
    
    # 모델 로드
    model = torch.load('/tmp/Qwen2.5-1.5B-Coder.pth')
    
    return {
        'statusCode': 200,
        'body': json.dumps('Model loaded successfully!')
    }
```

#### 3. Google Cloud Functions

```python
from google.cloud import storage

def gcloud_model_function(request):
    bucket_name = 'your-bucket-name'
    key = 'Qwen2.5-1.5B-Coder.pth'
    
    # GCS 파일 다운로드
    storage_client = storage.Client()
    blob = storage_client.bucket(bucket_name).blob(key)
    blob.download_to_filename('/tmp/Qwen2.5-1.5B-Coder.pth')
    
    # 모델 로드
    model = torch.load('/tmp/Qwen2.5-1.5B-Coder.pth')
    
    return {
        'statusCode': 200,
        'body': json.dumps('Model loaded successfully!')
    }
```

### 注意事项:

- **权限**: 다운로드하고 로드하는 위치에 적절한 권限을 설정해야 합니다.
- **文件大小**: Qwen2.5-1.5B-Coder 모델은 대규모의 파일입니다. 압축해제와 로드 시 필요한 시간이 오래 걸릴 수 있습니다.

이렇게, 다양한 환경에서 `Qwen2.5-1.5B-Coder` 모델을 효과적으로 활용할 수 있습니다.