<div align="center">

<img src="assets/logo.svg" width="96" alt="">

# t3code-research-workflow

**T3 Code 멀티 모델 연구 워크플로**

[![check](https://github.com/Jerry1654/t3code-research-workflow/actions/workflows/check.yml/badge.svg)](https://github.com/Jerry1654/t3code-research-workflow/actions/workflows/check.yml)
[![license](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)
![prompts](https://img.shields.io/badge/prompts-%E4%B8%AD%E6%96%87%20%C2%B7%20English-4C8DF6)
![T3 Code](https://img.shields.io/badge/T3%20Code-v0.1.14%20nightly-D97757)

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md)

</div>

[T3 Code](https://t3.codes)에서 세 계열의 모델을 함께 써서 연구를 진행하기 위한 프롬프트 파일과 구축 방법입니다. 한 모델이 리드로서 대화를 맡고, 나눌 가치가 있는 작업일 때만 조언, 구현, 리뷰, 브라우저 작업과 조사를 다른 모델에 위임합니다.

> [!NOTE]
> 실제로 쓰고 있는 개인 설정을 그대로 공개한 것입니다. 공개된 곳에서 계속 다듬고, 다른 사람이 따라 만들 수 있게 하기 위해서입니다. T3 Code의 공식 프로젝트가 아닙니다.

## 동작 방식

지금 대화하고 있는 모델이 언제나 **리드**입니다. 작은 일은 직접 답하고, 검증과 최종 전달을 책임집니다. 나머지는 모두 위임된 하위 작업이며, 리드에게 보고하고 다시 위임하지 않습니다.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture.ko.dark.svg">
  <img src="assets/architecture.ko.light.svg" alt="동작 방식" width="100%">
</picture>

| 역할 | 모델과 추론 수준 | 하는 일 | 절대 하지 않는 일 |
|---|---|---|---|
| **리드** | 대화 중인 모델(여기서는 Claude) | 인터페이스와 인수 기준을 정하고, 실험을 실행하고, 검증하고, 의견을 합치고, 커밋과 푸시를 하고, 전달한다 | 위임받은 쪽의 주장을 확인 없이 받아들이기 |
| **독립 자문** | `gemini-4-carbon` high | 리드의 초안을 보지 않고 쓰는 두 번째 계획, 외부로 나가는 글의 문장 단위 검토 | 파일 수정, 숫자나 인용 지어내기 |
| **구현** | `gpt-6.2-astra` xhigh | 확정된 인터페이스에 맞춰 큰 모듈을 구현한다(워크트리 없음). 변경한 파일을 scp로 리드 머신에 복사한다 | 실험 실행, 커밋, 푸시 |
| **리뷰** | `gpt-6.2-sol` high / xhigh | 읽기 전용으로 리뷰한다. 최대 두 라운드. 정해진 목록에 있는 부류의 문제만 결과를 막을 수 있다 | 스타일 취향 지적 |
| **브라우저와 조사** | `gpt-6.2-sol` high | 여러 단계의 브라우저 작업과 여러 출처의 조사. 출처 포함 | 프로젝트 파일 수정 |

핵심은 세 가지입니다.

| 나눌 가치가 있는 것만 위임한다 | 두 번째 의견은 블라인드로 받는다 | 지적은 검사로 바꾼다 |
|---|---|---|
| 평범한 질문과 작은 변경은 리드가 처리합니다. | 자문에게는 리드의 초안이 아니라 사용자의 원래 말을 줍니다. 리드는 동시에 자기 계획을 쓰고, 그다음 둘을 합칩니다. | 실수를 지적받으면 같은 커밋에 그 부류의 실수 전체를 막는 스크립트나 테스트를 추가합니다. 글로 된 규칙은 마지막 수단입니다. |

## 저장소 구성

```
prompts/
  zh/   원본. 실제로 쓰고 있는 파일
  en/   영어 번역. 검사 스크립트가 구조를 원본과 같게 유지
    LEAD.md            리드 규칙
    lead-workflow.md   역할별 delegate_task 매개변수
    CARBON.md          독립 자문 규칙
    GPT.md             구현, 리뷰, 브라우저와 조사 규칙
    entry/CLAUDE.md    Claude Code의 전역 지시 파일   (리드 머신)
    entry/AGENTS.md    Codex의 전역 지시 파일         (워커 머신)
    entry/GEMINI.md    Antigravity의 전역 지시 파일   (워커 머신)
scripts/t3rules.py     프롬프트 검사, 렌더링, 비교
config.example.env     머신마다 다른 세 가지 값
assets/                README 그림. scripts/make_figures.py로 생성
```

엔트리 파일 세 개는 짧은 분기 역할만 합니다. 각 파일은 자기 모델에게 자신이 리드인지 위임된 하위 작업인지 판단하게 하고, 어떤 규칙 파일을 읽을지 알려 줍니다. 나머지는 모두 규칙 파일에 있고, 각 세션은 자기 역할의 규칙 파일만 읽습니다.

머신마다 다른 세 가지 값은 프롬프트에 자리표시자로 적혀 있고, 렌더링할 때 `local.env`에서 채워집니다. 워커의 호스트 이름(`{{WORKER_HOST}}`), 워커의 홈 디렉터리(`{{WORKER_HOME}}`), 리드 머신의 주소(`{{LEAD_IP}}`)입니다.

## 구축

두 머신 모두에 T3 Code가 설치되어 있어야 하고(여기서는 Linux 리드와 Windows 워커), 리드 머신에 Python 3.9 이상, 워커에서 리드로의 SSH 접속, 사용할 프로바이더의 계정이 필요합니다. 아래 단계는 두 대 구성을 재현합니다. 한 대만 쓴다면 [내 환경에 맞추기](#내-환경에-맞추기)를 보세요.

1. **두 머신 모두에서 T3 Code를 서비스로 실행하고**, 로컬 네트워크에서 접근할 수 있게 합니다.

   ```sh
   t3 up --lan
   ```

2. **프로바이더를 설치하고 로그인합니다.** 리드 머신에서는 Claude Code, 워커 머신에서는 Codex와 Antigravity입니다. 그다음 T3 Code의 프로바이더 설정에서 각각 활성화합니다.

3. **워커를 리드에 연결합니다.** 리드 머신에서 *Settings → Labs → Linked environments*를 켭니다. 워커에서 `t3 pair`를 실행해 페어링 코드를 받은 뒤(기본값으로 5분 후 만료됩니다), 리드에서 다음을 실행합니다. `<워커 URL>`은 워커의 T3 Code가 LAN에서 응답하는 주소입니다.

   ```sh
   t3 environment link <워커 URL> --pairing-code <코드> --access full-access
   t3 environment list        # 워커가 연결 가능한 상태로 표시되어야 함
   ```

4. **워커가 리드로 파일을 복사할 수 있게 합니다.** 워커의 SSH 공개 키를 리드 머신의 `~/.ssh/authorized_keys`에 추가하고, `LEAD_IP`에 적을 주소로 워커에서 `scp`를 한 번 시험해, 호스트 키 확인과 비밀번호 없는 로그인을 미리 끝내 둡니다.

5. **리드 머신에서, 이 저장소의 클론으로 프롬프트를 렌더링합니다.**

   ```sh
   cp config.example.env local.env      # 그다음 local.env를 편집
   python3 scripts/t3rules.py render --lang en     # 또는 --lang zh
   ```

   `build/lead/`와 `build/worker/`가 만들어집니다. 둘 다 해당 머신의 홈 디렉터리를 기준으로 배치되어 있습니다.

6. **설치합니다.** `build/lead/.t3`의 내용을 리드 머신의 `~/.t3`에, `build/worker/.t3`의 내용을 워커 홈 디렉터리의 `.t3`에 복사합니다. 이어서 엔트리 파일 세 개를 설치합니다. `build/lead/.claude/CLAUDE.md`는 리드의 `~/.claude/CLAUDE.md`로, `build/worker/.codex/AGENTS.md`와 `build/worker/.gemini/GEMINI.md`는 워커 홈 디렉터리의 같은 경로로 갑니다. 이들은 전역 지시 파일입니다. 이미 있다면 덮어쓰지 말고 렌더링된 내용을 덧붙이세요.

7. **시험합니다.** 리드 머신에서 Claude 스레드를 열고, 워커와의 연결을 검증하고 응답을 그대로 가져오라고 요청합니다. 그다음 실험 설계처럼 실질적인 절충이 있는 계획을 요청하고, 워커에 자문 스레드가 나타나는지 확인합니다.

## 반복 개선

저장소가 원본이고, 설치된 파일은 빌드 결과물입니다.

```sh
# 1. prompts/zh/... 를 고치고 같은 수정을 prompts/en/... 에도 반영
python3 scripts/t3rules.py check         # 개인정보 검사, 자리표시자, 중·영 일치, README 일치
python3 scripts/t3rules.py diff-lead     # 이 홈 디렉터리에서 무엇이 바뀌는지
python3 scripts/t3rules.py render --lang en   # 또는 --lang zh. 그다음 6단계처럼 build/ 를 복사
```

`check`는 다음 경우에 실패합니다. 공개될 파일에 사설 IP 주소, 홈 디렉터리 경로, Windows 기본 호스트 이름, 이메일 주소, 토큰처럼 보이는 문자열이 있을 때. 어떤 프롬프트가 한 언어에만 있을 때. 두 언어의 제목, 항목 수, 표의 행 수, 자리표시자, 코드 식별자가 다를 때. 각 언어의 README가 서로 링크하지 않거나 절의 수가 다를 때. 푸시할 때마다 CI에서 같은 명령이 실행됩니다. `assets/`의 그림이 `scripts/make_figures.py`가 생성한 것과 다를 때도 실패합니다.

## 내 환경에 맞추기

- **머신 한 대.** 모든 프로바이더가 같은 머신에 있다면 `LEAD.md`, `lead-workflow.md`, `GPT.md`에서 `environmentId` 관련 지시와 "cross-machine delivery" 문구를 지우고, 구현 역할에 `isolation: "worktree"`를 지정합니다. 그러면 리드가 검증하고 병합할 때까지 변경이 별도의 체크아웃에 머뭅니다.
- **다른 모델.** 모델 ID와 추론 수준은 `LEAD.md`와 `lead-workflow.md`의 역할 표에 적혀 있습니다. T3 Code 스레드에서 모델에게 `orchestrator_capabilities` 도구를 호출하게 하고, 그 결과에 맞춰 바꾸세요. 자문은 리드와 다른 계열의 모델로 두세요.
- **다른 연구 분야.** `LEAD.md`의 "Data and experiments"와 "Review" 절, 그리고 `GPT.md`의 차단 항목 목록은 머신러닝 논문을 전제로 합니다. 시드, 절제 실험, 공개 벤치마크, 고정된 가중치입니다. 자신의 일에서 깨면 안 되는 조건으로 바꾸고 나머지는 그대로 두세요.
- **말투와 언어.** `LEAD.md`의 첫 절이 대화 언어와 말투를 정합니다. 개인 취향이니 자유롭게 바꾸세요.

## 설계 메모

- **규칙에는 무엇을 할지만 쓰고, 이유는 쓰지 않는다.** 경위, 날짜, 이유는 규칙 파일에 넣지 않습니다. 덕분에 각 파일은 그 역할이 세션을 시작할 때마다 전문을 읽을 수 있을 만큼 짧게 유지됩니다.
- **리드가 검증하고, 위임받은 쪽은 보고한다.** 작업 ID를 받았다고 성공한 것이 아니고, 완전한 답장을 읽었다고 검증한 것이 아닙니다. 실험, 커밋, 푸시는 리드만 합니다.
- **쓸 수 없으면 막혔다고 보고한다.** 모델이나 도구가 없으면 리드는 말없이 다른 모델로 바꾸지 않고 그 사실을 보고합니다.
- **리뷰에는 한도가 있다.** 최대 두 라운드이고, 정해진 부류의 문제만 결과를 막을 수 있습니다. 나머지는 제안입니다.
- **모든 일에 조심하는 대신, 먼저 물어볼 목록을 둔다.** 데이터 삭제, 지출, 외부 전송, 전역 설정 변경 전에는 리드가 먼저 묻고, 그 밖의 일은 묻지 않고 진행합니다.

## 배경 및 감사의 말

이 워크플로의 아이디어는 **卡兹克(Kazike)**님의 샤오홍슈(Xiaohongshu) 글에서 영감을 얻었습니다. 이 자리를 빌려 감사드립니다. 번거로워서 에이전트를 직접 처음부터 만들지는 않았고, 예전에는 단일 에이전트에 세 계열 모델을 모두 붙여 보기도 했지만 늘 호환성 문제가 남았습니다.

[T3 Code](https://t3.codes)로 옮겨 온 뒤에는 이런 불편이 크게 줄었습니다. 현재 Antigravity 지원이 잘 갖춰져 있고, Cockpit Tools와 함께 써도 T3 Code와 매끄럽게 연동됩니다. 게다가 T3 Code 자체도 기능이 매우 강력해 멀티 머신 에이전트 협업과 모바일 직접 연결을 지원하고, 개인적으로 좋아하는 Codex 스타일 인터페이스에 모든 컴포넌트 정보도 원하는 대로 커스터마이즈할 수 있습니다.

리드를 별도 머신에 둔 이유는 그 머신이 실험용 장비이고, 엄격한 환경 격리 안에서 Claude를 제한해 두고 있기 때문입니다. 로컬 머신에는 그만큼 까다로운 환경 제약이 없어서 가벼운 작업은 로컬에서 바로 처리할 수 있습니다. 각자의 환경과 필요에 맞게 멀티 에이전트 협업 구성을 자유롭게 커스터마이즈해 보시길 바랍니다.

앞으로는 `autoresearch` 하네스 프레임워크도 연구해 볼 계획입니다.

## 라이선스

[MIT](LICENSE). 모델 이름, 도구 이름, T3 Code의 동작은 2026년 12월 T3 Code v0.1.14 nightly 빌드에서 확인한 내용이며, 앞으로 바뀝니다.
