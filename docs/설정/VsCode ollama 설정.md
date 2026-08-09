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