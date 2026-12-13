# RIDI PAPER PRO (E70Q10): Android 8.0 / 8.1 / 10 비교

RIDI PAPER PRO(Netronix E70Q10, NXP i.MX6SoloLite)용 비공식 Android 이미지의 버전별 차이를 정리한 문서입니다.
8.0은 [INO-33/ridi-paper-pro](https://github.com/INO-33/ridi-paper-pro)의 작업이며, 8.1과 10은 이를 바탕으로 이식했습니다.

> [!WARNING]
> RIDI 공식 펌웨어가 아닙니다. 설치 중 기기가 부팅되지 않거나 데이터가 지워질 수 있습니다. 먼저 eMMC 전체를 백업하세요.

## 비교 기준

| 버전 | 기준 이미지 | 빌드 |
|---|---|---|
| 8.0 | INO-33 `RIDI8-261202` | 2026-11-30 |
| 8.1 | `final-20261210` | 2026-12-10 |
| 10 | `stab34c` | 2026-12-13, `e70q10.20261213.1735` |

버전, 보안 패치, 인증서 수, 메모리 값은 각 이미지에서 직접 읽었습니다. 8.0 이후 배포본과는 다를 수 있습니다.

## 플랫폼

| 항목 | 8.0 | 8.1 | 10 |
|---|---|---|---|
| Android / API | 8.0.0 / 26 | 8.1.0 / 27 | 10 / 29 |
| 소스 기준 | NXP O8.0.0_1.0.0 GA | AOSP `android-8.1.0_r81` | AOSP `android-10.0.0_r47` + `android-security-10.0.0_r75` |
| Linux 커널 | 4.9.17 | 4.9.17 | 4.9.337 |
| WebView (Chromium) | 138.0.7204.183 | 138.0.7204.183 | 160.0.8195.35 |
| 보안 패치 수준 | 2017-11-05 | 2017-12-05 | 2023-02-01 |
| 추가 보안 수정 | 없음 | 없음 | LineageOS 17.1에서 선별 (2026-04-19 커밋까지) |
| 시스템 루트 인증서 | 156개 | 135개 | 146개 (AOSP main 2025-02 기준, 3개 제거) |
| 화면 합성 | HWC1 | HWC1 | HWC 2.1, NEON 2D 합성 |
| OpenGL ES 표기 버전 | 1.1 | 2.0 | 2.0 |
| 소프트웨어 GL | libagl | libagl + Mesa swrast | Mesa swrast |
| 빌드 유형 | `user` | `user` | `user` |
| 앱 힙 (growthlimit / size) | 96 / 256 MB | 128 / 256 MB | 128 / 256 MB |
| 기본 dex2oat 필터 | `quicken` | `speed-profile` | `speed-profile` |

보안 관련 참고:

- `2023-02-01`은 Android 10이 포함된 마지막 공식 보안 게시판입니다. 커널과 vendor 패치 수준을 뜻하는 `-05`는 표시하지 않습니다.
- LineageOS 수정은 전부가 아니라 이 기기에 맞는 항목만 적용했습니다. 2026-04-19는 가져온 코드의 날짜이며 공식 패치 수준이 아닙니다.
- Linux 4.9.337은 4.9 LTS의 마지막 버전이며, 이후 공식 수정은 없습니다.

## 기능

| 기능 | 8.0 | 8.1 | 10 |
|---|:---:|:---:|:---:|
| 페이지 키, 전면 조명, 슬립 화면, 자석 커버 | O | O | O |
| XAPK 설치 | O | O | O |
| E-Ink 센터, 앱별 E-Ink 프로필 | - | O | O |
| 자동 전체 새로고침 횟수 설정 | - | O | O |
| 상단 빠른 패널 | - | O | O |
| 물리 버튼 동작 설정 | - | O | O |
| 사용자 글꼴, 글자 굵기 | - | O | O |
| 앱별 DPI | - | O | O |
| 전체 및 앱별 CPU 프로필 | - | O | O |
| 앱별 dexopt 방식 선택 | - | O | O |
| 자동 전원 끄기 | - | O | O |
| RidiLiteLauncher | - | O | O |
| 파일 앱 전용 화면 | O | O | 흑백 테마만 |
| exFAT 포맷 (`mkfs.exfat`) | - | - | O |
| 순환 진단 로그 켜기, 끄기, 삭제 | - | - | O |
| 기기 정보의 보안, 커널, WebView 버전 표시 | - | - | O |

## 8.0 → 8.1 주요 변경

- NXP 8.0 기반 소스를 AOSP `android-8.1.0_r81`로 옮기고 E70Q10에 필요한 NXP 변경만 유지
- E-Ink 센터, 상단 빠른 패널, 버튼 설정, 글꼴, CPU 프로필, RidiLiteLauncher 추가
- 512MB zRAM, lmkd, dexopt 등 저메모리 설정 조정
- 커널 sdcardfs의 이중 해제로 인한 부팅 반복 수정
- exFAT 5.8과 Wi-Fi 전원 관리 변경을 원작 2026-12-04 버전에서 반영

## 8.1 → 10 주요 변경

**플랫폼과 보안**

- AOSP 10으로 이식하고 8.1의 E-Ink 기능을 다시 적용, SELinux Enforcing 유지
- Linux 4.9.17에서 4.9.337로 병합, 사용하지 않는 드라이버 제거
- `cpufreq` 쓰기 전용 속성을 읽을 때 발생하던 커널 패닉 수정
- WebView를 Chromium 160으로 교체

**화면과 전원**

- HWC1에서 HWC 2.1로 전환, 빈 영역과 부팅 배경을 흰색으로 변경
- 부팅 애니메이션이 EGL 없이 바뀐 영역만 그리도록 변경
- `KEEP_SCREEN_ON`을 쓰는 리더 화면에서도 슬립 타이머가 동작하도록 수정
- 네트워크 전환 wakelock을 60초에서 5초로 단축
- CPU interactive governor, eMMC 및 SD I/O 설정 조정

**호환성과 안정성** (10 이식 과정에서 생긴 문제의 수정 포함)

- DRM HAL 누락으로 밀리의 서재가 종료되던 문제 수정
- SD 카드 자동 마운트, exFAT 검사와 포맷 추가
- 부팅 중 `system_server` 교착, 업데이트 후 앱 최적화 강등, SD 마운트 시 MediaProvider 종료 수정
- 왼쪽 가장자리 밝기 조절 오작동, 충전 LED 색, 런처 Wi-Fi 버튼 수정

## 확인 범위 (Android 10)

| 항목 | 상태 |
|---|---|
| 부팅, SELinux Enforcing, Wi-Fi, SD, 런처 | `stab34c` 실기기 확인 |
| 절전과 깨우기, Wi-Fi 재연결 | 같은 커널의 직전 빌드에서 짧게 확인 |
| 깊은 절전 24분 46초 중 깨어 있던 시간 71.5초 | 커널 4.9.17을 쓴 이전 빌드에서 측정 |
| 커널 4.9.337 장시간 사용 | 확인 필요 |
| 순정 4.4에서 10으로 직접 설치 | 실기기 기록 없음 |
| 기존 데이터를 유지한 8.x → 10 업그레이드 | 보장하지 않음, 초기화 설치 권장 |

## 알려진 제한

- WebGL을 지원하지 않습니다.
- E-Ink용 HWC 합성 최적화가 일부 남아 있습니다.
- 10에서 이전 빌드로 되돌리면 Keystore 키를 읽지 못해 앱에 다시 로그인해야 할 수 있습니다.
- `boot.img`와 `vendor.img`의 커널 모듈 버전이 맞아야 합니다. 세 이미지는 항상 한 묶음으로 설치하세요.

## SD 업로더

`PaperPro-SD-Uploader-20261213`은 Android 8, 8.1, 10 이미지를 SD 카드와 fastboot RAM 부팅으로 설치하는 Python/Tk 도구입니다.

| 작업 | 내용 |
|---|---|
| 처음 설치 | 순정 4.4 파티션을 재구성하고 설치합니다. 사용자 데이터가 초기화됩니다. |
| 업데이트 | 바뀐 4MiB 블록만 쓰고 전체를 다시 읽어 검증합니다. 초기화 옵션이 있습니다. |
| 사용자 데이터 초기화 | OS는 유지하고 `/data`만 초기화합니다. |
| 백업으로 되돌리기 | 이 도구로 만든 eMMC 전체 백업을 같은 기기에 복원합니다. |

Android 10 지원을 위해 커널과 Wi-Fi 모듈의 일치 검사, 같은 블록 건너뛰기, Android 10 설치 화면을 추가했습니다.

필요한 것: Python 3.10 이상과 Tkinter, fastboot, 16GB 이상 SD 카드

```sh
# Linux (SD 포맷에는 관리자 권한 필요)
sudo -E python3 ridi_gui.py
```

Windows는 `start.cmd`, macOS는 `start.command`로 실행합니다. 8.x에서 10으로 올릴 때는 **업데이트**와 **설치 후 userdata·cache 초기화**를 함께 선택하세요.

이 묶음은 Linux에서 실행과 8.1, 10 이미지 검증 및 패키지 생성을 확인했습니다. Windows와 macOS에서의 실제 설치는 확인하지 않았습니다. 이전 Windows 실행판 `PaperProSD.exe`는 Android 10 지원이 확인되지 않았습니다.

## 다운로드와 해시

다운로드: [릴리스 링크 입력]

| 파일 | SHA-256 |
|---|---|
| Android 8.1 `boot.img` | `9a543738cc946eef58a2e10917251cf8438a65f3295d3c945af83daab80dd849` |
| Android 8.1 `system.img` | `8314545b131dee7f673d261c9fa4333b015d2bb687c643dbbc0a767b4f997470` |
| Android 8.1 `vendor.img` | `03d5d15661fe30787d2e94276b7fdc604b68b6716c8785bb40509534f737357f` |
| Android 10 `boot.img` | `07711d922b63f216981541d8b9cabdd2e5d8502e1e8785bddf05d40f8b10b96e` |
| Android 10 `system.img` | `4db8b9f8596d7ebdcf2ae2abdead56c895620fa6dcf0884bc5d9a83e778d639a` |
| Android 10 `vendor.img` | `5cf0f95e56cecb851e637dbaf156f1d18887369178e6eff9c031165d5798f715` |
| `PaperPro-SD-Uploader-20261213.zip` | `8ee6d9a22b3f74f08f0b071094dd86ebc78a20437910aabcb81027040401f737` |

## 소스, 라이선스, 출처

- 커널 소스(GPL-2.0): [이 빌드에 해당하는 커널 소스 링크 입력]
- 8.0 원작과 설치 도구: [INO-33/ridi-paper-pro](https://github.com/INO-33/ridi-paper-pro), [ridi-paper-pro-sd-tools](https://github.com/INO-33/ridi-paper-pro-sd-tools)
- 플랫폼과 보안 수정: AOSP, NXP, LineageOS
- WebView: Chromium
- 각 구성 요소는 원래 라이선스를 따릅니다. 업로더에 쓰인 LZO와 SHA-256 코드의 고지는 `licenses/`에 있습니다.
- RIDI 상표, 순정 화면, 패널 waveform 등 기기에서 나온 자료에는 재사용 라이선스를 부여하지 않습니다. 이 이미지는 기존 RIDI PAPER PRO 사용자를 위한 것입니다.

이 프로젝트는 AI를 활용해 개발했습니다. 충분히 검증되지 않은 동작이 있을 수 있습니다.
