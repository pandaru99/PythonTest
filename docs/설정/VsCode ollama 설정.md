**qwen2.5-coder:1.5b + Ollama + Continue 설정 방법**

Radeon 780M(공유 메모리) 환경에 잘 맞는 가벼운 조합입니다.  
주로 **자동완성(Autocomplete)**용으로 최적화되어 있고, Chat도 같이 쓸 수 있습니다.

### 1. Ollama 모델 다운로드

터미널(또는 명령 프롬프트)에서 아래 명령어를 실행하세요.

```bash
# Ollama가 실행 중인지 확인
ollama serve

# 모델 다운로드 (약 1GB)
ollama pull qwen2.5-coder:1.5b

ollama pull qwen2.5-1.5B-Coder

ollama pull qwen3.6:35b
```

(선택) 자동완성에 더 좋은 base 버전을 원하면:
```bash
ollama pull qwen2.5-coder:1.5b-base
```

다운로드 확인:
```bash
ollama list
```

### 2. Continue 설정 파일 열기

1. VS Code에서 Continue 사이드바 열기
2. 하단 톱니바퀴 아이콘 클릭 → **Open Config**  
   또는  
   `Ctrl + Shift + P` → **Continue: Open Config File**

파일 위치:
- Windows: `%USERPROFILE%\.continue\config.yaml`
- macOS/Linux: `~/.continue/config.yaml`

### 3. 추천 설정 (config.yaml)

아래 내용을 **전체 교체**하거나 기존 내용에 맞춰 수정하세요.

#### 가장 추천 (1.5b를 자동완성 전용 + Chat에도 사용)

```yaml
name: Local Qwen 1.5B
version: 0.0.1
schema: v1

models:
  - name: Qwen2.5-Coder 1.5B
    provider: ollama
    model: qwen2.5-coder:1.5b
    apiBase: http://localhost:11434
    roles:
      - chat
      - edit
      - apply
      - autocomplete

  - name: Nomic Embed
    provider: ollama
    model: nomic-embed-text
    apiBase: http://localhost:11434
    roles:
      - embed
```

#### 자동완성만 1.5b로 쓰고 싶을 때 (Chat은 나중에 다른 모델로 바꿀 수 있음)

```yaml
name: Local Qwen Autocomplete
version: 0.0.1
schema: v1

models:
  - name: Qwen2.5-Coder 1.5B (Autocomplete)
    provider: ollama
    model: qwen2.5-coder:1.5b
    apiBase: http://localhost:11434
    roles:
      - autocomplete

  # Chat용으로 나중에 7b나 3b를 추가할 수 있음
  # - name: Qwen2.5-Coder 7B
  #   provider: ollama
  #   model: qwen2.5-coder:7b
  #   apiBase: http://localhost:11434
  #   roles:
  #     - chat
  #     - edit
  #     - apply
```

저장 후 VS Code를 한 번 재시작하거나 Continue에서 **Reload Config**를 눌러주세요.

### 4. 테스트 방법

1. 아무 코드 파일 열기
2. 코드를 입력하다가 멈추면 회색 글씨로 자동완성 제안이 나오는지 확인
3. `Tab` 키로 수락
4. Continue 채팅 창에서 질문해보기

### 추가 팁 (Radeon 780M 최적화)

- 자동완성이 느리면 `debounceDelay`를 늘려보세요 (아래처럼 추가 가능):
  ```yaml
  autocompleteOptions:
    debounceDelay: 300
    maxPromptTokens: 1024
  ```
- Embeddings도 쓰고 싶으면 추가로:
  ```bash
  ollama pull nomic-embed-text
  ```

설정 후 문제가 생기면 `ollama list` 결과나 config.yaml 내용을 알려주세요. 바로 수정해 드리겠습니다!


**Qwen3.6 Ollama 추천 모델**은 주로 **qwen3.6:27b** (dense)와 **qwen3.6:35b** (또는 **qwen3.6:35b-a3b**, MoE)입니다. Alibaba Qwen 팀의 최신 open-weight 모델로, agentic coding(프론트엔드 워크플로우·리포지토리 수준 추론)과 thinking preservation(이전 메시지 추론 맥락 유지)이 크게 강화됐습니다. Vision, tools, thinking 모드를 지원하며, context window는 256K입니다.

### 주요 비교 및 추천
| 모델 태그              | 아키텍처          | 대략 크기 (Q4 기준) | 특징 및 성능                          | 추천 상황                          | 명령어 예시 |
|------------------------|-------------------|---------------------|---------------------------------------|------------------------------------|-------------|
| **qwen3.6:27b**       | Dense 27B        | ~17GB              | 코딩 품질 최고 (SWE-bench Verified 77.2 등). 안정적·정확한 agentic coding | 코딩/에이전트 작업 우선, 품질 중시 (24GB VRAM 이상) | `ollama run qwen3.6:27b` |
| **qwen3.6:35b** / **35b-a3b** | MoE 35B total / ~3B active | ~22–24GB           | 속도 빠름 (동일 하드웨어에서 3~5배 정도). 일반 추론·대화에 반응성 좋음 | 속도·일상 사용 우선, 응답성 중시   | `ollama run qwen3.6:35b` 또는 `ollama run qwen3.6:35b-a3b` |
| **qwen3.6:latest**    | 주로 35b 계열    | ~24GB              | 기본 태그                             | 빠른 시작                         | `ollama run qwen3.6` |

- **코딩 특화**: 27B dense가 벤치마크에서 우위(이전 대형 MoE보다도 코딩 지표가 높음). Coding 전용 quant(예: `qwen3.6:27b-coding-*`)나 MTP 버전도 있습니다.
- **속도/효율**: 35B-A3B MoE가 활성 파라미터가 적어 토큰 생성 속도가 훨씬 빠릅니다.
- **Apple Silicon (Mac)**: `qwen3.6:27b-mlx` 또는 `qwen3.6:35b-mlx`를 추천합니다. Metal 최적화로 성능이 더 좋습니다.
- **하드웨어 가이드** (대략 Q4 기준, context와 overhead 고려):
  - 16GB 이하: 더 낮은 quant(커뮤니티 GGUF)나 이전 세대 모델 고려.
  - 24GB VRAM (RTX 3090/4090 등): 27b Q4~Q5 또는 35b Q4가 적합.
  - 32GB+: 더 높은 quant(Q5/Q6/Q8)나 full 버전으로 품질 극대화.
  - 장기 context나 vision 사용 시 VRAM이 추가로 필요합니다.

### 사용 방법
1. Ollama 설치 후:
   ```
   ollama pull qwen3.6:27b
   ollama run qwen3.6:27b
   ```
2. 코딩 에이전트 연동 예시: Claude Code, OpenClaw, Hermes 등과 함께 `ollama launch claude --model qwen3.6:27b` 형태로 사용 가능.
3. Thinking 모드와 일반 모드를 전환할 수 있으며, tools 지원으로 agent 워크플로우에 적합합니다.

공식 라이브러리(ollama.com/library/qwen3.6)에 30개 이상의 태그(quant, MLX, MTP, coding 등)가 있으니, `ollama list`나 사이트에서 하드웨어에 맞는 것을 확인하세요. 커뮤니티 uncensored/abliterated 버전도 많지만, 기본 공식 모델을 먼저 추천합니다.

하드웨어(VRAM/RAM, GPU/Mac 여부)나 주요 용도(순수 코딩, 일반 대화, vision 등)를 알려주시면 더 구체적으로 추천해 드리겠습니다.


**하드웨어 사양(16GB RAM, Radeon 780M 6GB 공유 메모리)에 맞는 Ollama + VS Code 추천 모델과 Continue.dev YAML 설정**입니다.

Qwen3.6 27B/35B는 크기가 너무 커서(17GB+) 불가능합니다. 사용 가능한 메모리(~9.7GB)와 iGPU 공유를 고려해 **7B~8B급 코딩 특화 모델**을 추천합니다. 이 정도면 OS + VS Code + 모델을 동시에 돌리면서 실용적인 속도를 기대할 수 있습니다(GPU 오프로드 시 대략 10~20 t/s 수준, CPU 위주일 경우 더 느림).

### 추천 모델 (우선순위 순)
1. **메인 채팅/편집/에이전트용**: `qwen2.5-coder:7b` (~4.7~6GB)  
   - 코딩에 최적화, FIM(Fill-in-the-Middle) 지원, 16GB RAM 환경에서 가장 안정적.
2. **자동완성(Autocomplete)용**: `qwen2.5-coder:1.5b` (~1GB)  
   - 빠르고 가벼워 실시간 탭 완성에 적합.
3. **대안 (일반 + 추론)**: `qwen3:8b` 또는 `qwen3:4b` (더 가볍게 쓰고 싶을 때).  
4. **임베딩**: `nomic-embed-text` (파일 검색/컨텍스트용).

**설치 명령어** (터미널에서 실행):
```bash
ollama pull qwen2.5-coder:7b
ollama pull qwen2.5-coder:1.5b
ollama pull nomic-embed-text
```

테스트:
```bash
ollama run qwen2.5-coder:7b "Python으로 간단한 정렬 함수 작성해줘"
```

AMD 780M은 Vulkan 백엔드로 동작하는 경우가 많습니다. Ollama가 GPU를 제대로 쓰는지 `ollama ps`로 확인하세요. 필요 시 환경 변수 `OLLAMA_VULKAN=1` 등을 설정할 수 있습니다.

### VS Code + Continue.dev 설정
1. VS Code에서 **Continue** 확장 프로그램 설치.
2. Continue 사이드바 → 기어 아이콘 → **Open Config** (또는 `Ctrl+Shift+P` → “Continue: Open Config”).
3. `~/.continue/config.yaml` (또는 Windows: `%USERPROFILE%\.continue\config.yaml`) 파일을 아래 내용으로 교체/추가.

**추천 config.yaml** (16GB RAM 최적화):
```yaml
name: Local Coding (16GB AMD)
version: 0.0.1
schema: v1

models:
  # 메인 채팅 / 코드 편집 / Apply
  - name: Qwen2.5-Coder 7B
    provider: ollama
    model: qwen2.5-coder:7b
    apiBase: http://localhost:11434
    roles:
      - chat
      - edit
      - apply
    defaultCompletionOptions:
      contextLength: 8192      # 메모리 여유를 위해 너무 크게 잡지 않음 (필요시 4096으로 줄이기)
      temperature: 0.1
      maxTokens: 2048

  # 실시간 자동완성 (가벼운 모델)
  - name: Qwen2.5-Coder 1.5B (Autocomplete)
    provider: ollama
    model: qwen2.5-coder:1.5b
    apiBase: http://localhost:11434
    roles:
      - autocomplete
    autocompleteOptions:
      disable: false
      maxPromptTokens: 1024
      debounceDelay: 250
      onlyMyCode: true

  # 임베딩 (파일/코드베이스 검색용)
  - name: Nomic Embed
    provider: ollama
    model: nomic-embed-text
    roles:
      - embed

# 선택 사항: 규칙
rules:
  - 한국어로 답변하고, 코드는 명확하게 설명해주세요.
  - 코드를 수정할 때는 변경 이유를 간단히 적어주세요.
```

### 사용 팁
- Continue에서 모델을 선택하고 채팅하거나 `@file`로 파일을 참조하세요.
- 메모리가 부족하면 `contextLength`를 4096으로 낮추거나, 메인 모델을 `qwen2.5-coder:3b` / `qwen3:4b`로 교체하세요.
- 여러 모델을 동시에 로드하지 말고, 필요할 때만 전환하세요 (`ollama stop`으로 정리 가능).
- 속도가 느리면 다른 프로그램을 종료하고, Ollama를 재시작해 보세요.
- Agent 모드를 쓰려면 모델이 tool_use를 지원하는지 확인하고 `capabilities: [tool_use]`를 추가할 수 있습니다.

이 설정으로 VS Code에서 로컬 코딩 어시스턴트로 충분히 활용 가능합니다. 특정 언어(Python, JS 등)나 더 가벼운/무거운 옵션이 필요하면 알려주세요!