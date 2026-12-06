# RIDI PAPER PRO (E70Q10) Android 업그레이드 검토 보고서

작성일: 2026-12-06  
목적: 현재 Android 8.0 ROM 안정화 완료 후 착수할 **Android 8.1 (`android-8.1.0_r81`) 마이너 업그레이드 체크리스트** 및 **Android 10 진입을 위한 HWC 2.1 전환 설계** 정리.

---

## 1. 현재 기준 환경 (2026-12-06 기준)

| 항목 | 현재 구성 |
|---|---|
| 기기 | RIDI PAPER PRO / Netronix E70Q10 |
| SoC | NXP i.MX6SoloLite (단일 코어 ARMv7-A Cortex-A9, 3D GPU 없음, 2D PxP + EPDC) |
| 메모리 | 1GB DDR (`mem=1018M`) + 50% zRAM (512MB) |
| eMMC 파티션 | `boot` 32MB(현 9.6MB), `system` 1024MB(현 409MB), `vendor` 256MB(현 16MB), `data` ~6GB |
| Android 기준선 | Android 8.0 · NXP `O8.0.0_1.0.0 GA` (`android-8.0.0_r25`) |
| 커널 | Linux 4.9.17 (`vendor/nxp-opensource/kernel_imx`, `e70q10_defconfig`) |
| 화면 / 그래픽 | EPDC E Ink (`epdc_ED078KH1.fw`), `TARGET_USES_HWC2 := false`, `hwcomposer_v10`, `gralloc_v1`, `libagl` + `libpxp` (Mesa `swrast`는 옵션) |
| WebView | Chromium M138 (`138.0.7204.183`, Android 8/9 지원 마지막 버전; **M139부터 Android 10+ 필수**) |
| 기본 빌드 대상 | `e70q10_reference-eng` |
| 패치 / 작업 상태 | `ridi-android-changes/projects.json` 23개 프로젝트 (38,374줄) + `ridi-manifest/patches/0001~0011` (누적 157파일) + 로컬 미커밋 작업분 |

---

## 2. 버전별 업그레이드 가능성 요약 및 강점·제약

| 대상 버전 | 구분 | 실현 가능성 | 커널(4.9.17) | 현 그래픽 경로(HWC1+AGL+PxP) | 핵심 이득 | 예상 공수 | 추천도 |
|---|---|---|---|---|---|---|---|
| **Android 8.0.0 (`r51`)** | 8.0 패치 | **매우 높음** | 그대로 유지 | 그대로 유지 | 보안 백포트(~2020.10), 버그 수정 | 낮음 | 보안 정비만 원할 때 |
| **Android 8.1.0 (`r81`)** | **마이너 (API 27)** | **높음** | 그대로 유지 | **그대로 유지 가능** | **Android 8.1 Go** 메모리 최적화, Oreo 최종 안정판 | 중 | **현 아키텍처 유지 시 최선** |
| **Android 9 (Pie, API 28)** | **메이저** | 중간 (재설계 필요) | 4.9 유지(소폭 백포트) | **불가 (HWC1 삭제, GLES2 강제)** | API 28 외 실익 적음 (WebView 여전히 M138 상한) | 상 | **비추천 (가성비 최악)** |
| **Android 10 Go (Q, API 29)** | **메이저** | 낮음~중간 (대규모) | 4.9.x 후기/4.14 백포트 필요 | **불가 (HWC2 전용 재작성 필수)** | **Chromium M139+ 최신 WebView**, 최신 앱 호환, 10 Go(512MB+) | 매우 상 | **메이저 도전 시 유일한 실익 분기점** |
| **Android 11+ (API 30+)** | **메이저** | 매우 낮음 | 4.14/4.19~5.x 재포팅 | 불가 + SkiaGL/VK 전환 | 최신 API | 극상 | **비추천 (HW 한계 초과)** |

### 현재 구조의 강점 (일반 AOSP 포팅 대비 유리한 점)
1. **폐쇄형 GPU/코덱/OMX 벤더 블롭 없음:** `BoardConfig.mk`에서 `PREBUILT_FSL_IMX_GPU := false`, `PREBUILT_FSL_IMX_CODEC := false`, `PREBUILT_FSL_IMX_OMX := false`로 완전히 배제되어 있습니다. 기기 고유 자산은 사실상 `epdc_ED078KH1.fw`와 GPL 소스 빌드 `8189fs.ko`뿐이므로 소스 레벨 포팅이 가능합니다.
2. **파티션 여유:** `system` 1024MB(현재 409MB), `vendor` 256MB(현재 16MB), `boot` 32MB(현재 9.6MB)로 Android 8.1~10 미니멀 빌드까지 용량 여유가 있습니다.

### 4대 결정적 제약
1. **NXP 공식 BSP 종료선:** `O8.0.0_1.0.0 GA`가 i.MX6SoloLite(`evk_6sl`)를 공식 지원하는 마지막 NXP Android BSP입니다. (`O8.1.0`/`P9.0.0` 이후 BSP는 i.MX8 중심)
2. **HWC1 + AGL + `gralloc_v1` 의존성:** i.MX6SL은 3D GPU가 없으며, `GRAPHICS_BRINGUP.md` 실측상 Mesa `softpipe` GLES2는 1872×1404 1쿼드 렌더링에 **4,194ms**가 걸려 SurfaceFlinger 주 컴포지터로 사용할 수 없습니다.
3. **패치 규모:** 23개 AOSP/NXP 프로젝트(38,374줄) + 로컬 누적 패치(`0001~0011`, 157파일)가 존재합니다.
4. **WebView 경계선:** 이미 탑재된 **Chromium M138**이 Android 8.0 / 8.1 / 9를 지원하는 마지막 버전이며, **M139부터 Android 10 (API 29) 이상**을 요구합니다.

---

# Part 1. Android 8.1 (`android-8.1.0_r81`) 마이그레이션 상세 체크리스트

## Step 0. 착수 전 선행 작업 (현재 8.0 안정판 고정)
현재 워크스페이스(2026-12-06 기준)에는 체크포인트(`2026-11-22`) 이후 로컬 작업분이 10개 저장소(`device/ridi/e70q10` 26, `frameworks/base` 28, `Settings` 40, `LatinIME` 7, `kernel_imx` 7, `frameworks/native` 2, `vendor/nxp-opensource/imx` 2, `build/make` 1, `device/fsl` 1, `system/core` 1)와 `ridi-manifest/patches/0001~0011`에 남아 있습니다.
- [ ] 현재 8.0 롬 안정화 후 모든 로컬 변경분을 `ridi-android-changes` + 7개 저장소의 **깨끗한 체크포인트 커밋/태그로 고정**
- [ ] `device/ridi/e70q10`, `kernel_imx`, `ridi-manifest`에 `android-8.1` 작업 브랜치 분기

## Step 1. 베이스 트리 전환 (NXP O8.0.0 → AOSP `android-8.1.0_r81`)
`default.xml`의 NXP 포크(`remote="imx-*"`) 27개 프로젝트 중 E70Q10에 불필요한 대다수를 순정 AOSP `android-8.1.0_r81`로 치환합니다.
- [ ] **순정 AOSP `android-8.1.0_r81`로 치환 (20+개):** `Bluetooth`, `Camera2`, `LegacyCamera`, `Gallery2`, `Music`, `DeskClock`, `SoundRecorder`, `hardware/broadcom/libbt`, `bootable/recovery`, `external/f2fs-tools`, `external/tinyalsa`, `frameworks/av`, `frameworks/layoutlib`, `system/tools/bpt`, `fsl_imx_demo` 등
- [ ] **NXP diff 선별 유지 (5~6개):**
  - `device/fsl` (`imx6/soc/imx6sl.mk`, `imx6/BoardConfigCommon.mk`, `common/kernel-headers/linux/mxcfb.h`, `imx6/sepolicy`) — NXP O8.0.0 커밋 기반 유지
  - `vendor/nxp-opensource/imx` (`display/gralloc_v1`, `display/hwcomposer_v10`, `lights/fsl_lights.c`) — 유지 및 8.1 빌드 확인
  - `vendor/nxp-opensource/imx-lib` (`libpxp` + `mmap64` 패치) — 유지
  - `build/make`, `build/soong` — NXP의 `/vendor/` 경로 및 커널 빌드 훅만 8.1로 cherry-pick
  - `system/core`, `system/extras`, `frameworks/base`, `frameworks/native` — NXP 커밋 중 E70Q10 필수 항목(`sync` fence 등)만 8.1 위로 이식

## Step 2. 23개 패치 프로젝트별 영향도 및 리베이스 체크리스트

### 🔴 고위험 (충돌 집중 / 수동 리베이스)
- [ ] **`frameworks/base` (180파일 / ~11,000줄 + 로컬 28파일):**
  - `StatusBar`, `NavigationBarFragment`, `PhoneWindowManager`, `ActivityManagerService`, `PackageManagerService` 8.1 시그니처 변화 반영
  - RIDI 신규 클래스(`com.android.systemui.ridi.*`, `RidiEinkProfileManager`, `RidiAppRefreshController`, `RidiWifiSleepController`, `RidiPageRefreshChord` 등)는 파일 단위 복사 후 훅 지점만 재연결
- [ ] **`packages/apps/Settings` (129파일 / ~9,730줄 + 로컬 40파일):**
  - 8.1 Settings Dashboard / `PreferenceController` 구조 변경에 맞춰 E Ink 전용 설정 화면 이식
- [ ] **`frameworks/native` (27파일 / ~2,323줄 + 로컬 2파일):**
  - `SurfaceFlinger_hwc1.cpp`, `HWComposer_hwc1.cpp`, `libagl`은 **8.1에 그대로 존재**
  - `BufferQueueProducer` / `IGraphicBufferProducer` / `ISurfaceComposer`의 `mEinkUpdateMode`·`submitEinkSleepOverlay`·`setFramebufferTargetDamage` 및 `RenderEngine.cpp`(`ro.sf.force_gles1`) 패치 리베이스
- [ ] **`packages/apps/DocumentsUI` (60파일 / ~4,797줄):**
  - 8.1 UI/권한 리팩터링 반영 및 E Ink 흑백 테마·목록 커스터마이징 충돌 해소

### 🟡 중위험 (부분 수정 필요)
- [ ] `packages/apps/Browser2` (27파일 / 2,593줄): 8.1 리베이스 및 WebView M138 연동 확인
- [ ] `packages/inputmethods/LatinIME` (22파일 / 1,416줄 + 로컬 7파일): E Ink 키보드 레이아웃/테마 리베이스
- [ ] `packages/apps/PackageInstaller` (10파일 / 776줄): 8.1 설치 UI 변경점 반영
- [ ] `system/sepolicy` (8파일 / 246줄): 8.1 Treble `private`/`public`/`vendor` sepolicy 매핑(`27.0.cil`) 및 `neverallow` 통과 확인
- [ ] `system/core`, `system/extras` (8파일 / 174줄): `init` / `fs_mgr` / `adb` 8.1 변경 확인
- [ ] `frameworks/opt/net/wifi`, `system/connectivity/wificond` (7파일 / 321줄): RTL8189FTV(`8189fs.ko`) + `nl80211` 스캔/절전 패치 및 `IWifi@1.0`/`ISupplicant@1.0` 호환 확인
- [ ] `external/mesa3d` (2파일 / 352줄): 8.1 Mesa 트리에 `swrast` fallback 패치 재적용

### 🟢 저위험 (거의 무수정 이식)
- [ ] `vendor/nxp-opensource/imx` (12파일 / 3,857줄), `vendor/nxp-opensource/imx-lib` (1파일 / 21줄), `hardware/libhardware` (`include/hardware/ridi_eink.h` 등 2파일 / 82줄)
- [ ] `frameworks/av` (118줄), `packages/providers/DownloadProvider` (13줄), `device/generic/goldfish*` (에뮬레이터용)
- [ ] `prebuilts/clang/host/linux-x86`, `prebuilts/gcc/...`: 8.1 AOSP prebuilt 툴체인에 호스트(Ubuntu 24.04) 호환 패치 재적용 (Java 8 / Python 2 / `host-compat` 환경 동일)

## Step 3. Android 8.1 전용 설정 및 Go 최적화
- [ ] **VNDK / Treble:** 초기 bring-up 시 `BOARD_VNDK_VERSION` 비강제로 부팅 확인 후 단계적 정리
- [ ] **Android 8.1 Go 프로파일 적용 검토 (`e70q10_reference.mk`):**
  - `ro.config.low_ram=true` + 기존 512MB zRAM 튜닝 결합 효과 검증
  - `build/target/product/go_defaults_common.mk` 중 E70Q10에 유리한 항목(ART `quicken`/메모리 제한, `lmkd` 임계치, 배경 제한) 선택 적용 (`WITH_DEXPREOPT_BOOT_IMG_ONLY := true`는 유지)
- [ ] **WebView M138:** 기존 `device/ridi/e70q10/webview/SystemWebView.apk` 그대로 호환
- [ ] **커널 (`Linux 4.9.17`):** 커널 변경 불필요 (`8189fs.ko` vermagic 유지), 부팅 시 SELinux 정책 버전 호환만 확인

## Step 4. 8.1 검증 게이트
1. `e70q10_reference-eng` 빌드 성공 및 `system.img`/`vendor.img` 크기 확인 (`1024MB`/`256MB` 이내)
2. RAM/SD 부팅 → `SurfaceFlinger_hwc1` + `libagl` + `gralloc_v1` EPDC 초기 리프레시 및 `E70Q10_EPDC` 로그 확인
3. `RidiPaperLauncher` / `RidiLiteLauncher`, 터치(`cyttsp5`), 전면등(`fsl_lights`), Wi-Fi(`8189fs.ko`), WebView M138, 슬립 오버레이(`ridi_eink.h`), 자동 전체 리프레시 카운터 검증
4. `user` 빌드에서 SELinux `enforcing` 모드 부팅 및 `avc: denied` 전수 점검

---
---

# Part 2. Android 10 진입을 위한 HWC 2.1 전환 설계

## 1. 현재 그래픽 경로와 Android 9/10에서 깨지는 지점

```text
[현재 Android 8.0 경로]
App (CPU Skia) ──(mEinkUpdateMode)──▶ BufferQueue ──▶ SurfaceFlinger_hwc1
                                                          │ (1) 모든 레이어를 AGL/PixelFlinger(GLES1)로
                                                          │     RGB565 fb0 페이지(1408×1872×3)에 합성
                                                          ▼
                                                    HWComposer_hwc1
                                                          │ (2) HWC_FRAMEBUFFER 고정 + display dirty rect 전달
                                                          │     + sleep overlay (reserved_proc)
                                                          ▼
                                                 hwcomposer_v10 (HWC 1.0)
                                                          │ (3) framebuffer_device_t::post() +
                                                          │     reserved_proc[0..4] 직접 함수포인터 호출
                                                          ▼
                                               gralloc_v1/framebuffer.cpp
                                                          │ (4) 2,650줄 EPDC 엔진: shadow diff, LUT,
                                                          │     waveform 정책, auto full-refresh, sleep barrier
                                                          ▼
                                              /dev/graphics/fb0 (MXCFB_SEND_UPDATE)
```

### Android 9/10에서 깨지는 4가지 지점
1. **`SurfaceFlinger_hwc1` / `TARGET_USES_HWC2 := false` 삭제:** `android.hardware.graphics.composer@2.1` HIDL 강제. 현 `hwcomposer_v10`은 `HWC2On1Adapter`(HWC 1.1+ 요구)로도 래핑 불가.
2. **`libagl` (`GLES11RenderEngine`) 삭제 및 GLES 2.0+ 강제:** 3D GPU 없는 E70Q10에서 `CLIENT` 합성이 발생하면 Mesa `softpipe` 기준 프레임당 **~4.2초**로 사용 불가.
3. **`gralloc_v1` `reserved_proc[0..4]` 및 `SF_START_GRAPHICS_ALLOCATOR_SERVICE := true` 충돌:** out-of-process HIDL `allocator`/`mapper` 구조에서 `fb0` 핸들·함수포인터 직접 공유 불가.
4. **NXP `hwcomposer_v20` + `libfsldisplay` 재사용 불가:** 공개 트리에 없는 독점 `libg2d`/`g2dExt.h`에 의존하며 EPDC `MXCFB_SEND_UPDATE`도 미지원.

---

## 2. 목표 HWC 2.1 아키텍처 (3D GPU 없는 E Ink 전용 설계)

핵심 전략은 **① 기존 2,650줄 EPDC 엔진을 라이브러리로 추출해 100% 재사용**하고, **② HWC 2.1 HAL이 자체 NEON+PxP 2D 합성기(`DEVICE` composition)로 99%+ 프레임을 직접 합성해 GLES2 `RenderEngine` 호출을 우회**하는 것입니다.

```text
[목표 HWC 2.1 + Android 10 대응 경로]
App (CPU Skia) ──▶ BufferQueue ──▶ SurfaceFlinger (표준 HWC2)
                                       │  (CLIENT fallback 시에만 Mesa swrast 최소 사용;
                                       │   정상 프레임 99%+는 DEVICE 합성으로 GLES2 미호출)
                                       ▼ (HIDL hwbinder)
                         android.hardware.graphics.composer@2.1-service
                         (동일 프로세스 내 vendor.ridi.eink@1.0 서비스 공존)
                                       │
                         ┌─────────────┴─────────────┐
                         ▼                           ▼
               E70Q10Hwc2Device              IEinkControl (HIDL)
               (validate/present)        (sleep overlay, LUT/refresh 제어)
                         │                           │
                         ▼                           │
              E70Q10Compositor                       │
        ┌────────────────┴────────────────┐          │
        │ Fast Path 1: 단일 불투명 레이어  │          │
        │   → NEON / libpxp 직변환(RGB565)│          │
        │ Fast Path 2: 다중 레이어(2~6개) │          │
        │   → Dirty-rect 클리핑 NEON      │          │
        │     SRC_OVER 알파 블렌딩        │          │
        └────────────────┬────────────────┘          │
                         ▼                           ▼
                   libe70q10_epdc  ◀─────────────────┘
            (현 framebuffer.cpp + epdc_pixel_ops.h 추출:
             fb0 3페이지 독점 관리, shadow diff, waveform,
             auto full-refresh, LUT, sleep marker barrier)
                         │
                         ▼
               /dev/graphics/fb0 (MXCFB_SEND_UPDATE)
```

---

## 3. 컴포넌트별 상세 설계

### (1) `libe70q10_epdc` — 기존 EPDC 엔진 추출
- `gralloc_v1/framebuffer.cpp` + `epdc_pixel_ops.h`에서 `framebuffer_device_t` 래퍼만 제거해 순수 C++ `EpdcEngine` 클래스로 분리.
- `EpdcEngine`이 `/dev/graphics/fb0`의 3페이지(`1408 × 1872 × 2B`)를 독점 `mmap`·관리.
- **`gralloc` 정상화:** `GRALLOC_USAGE_HW_FB` 및 `gralloc_priv.h`의 allocator/mapper 이중 refcount 해킹, `SF_START_GRAPHICS_ALLOCATOR_SERVICE := true`를 제거하고 표준 out-of-process `allocator@2.0`/`mapper@2.0` (Android 10 `mapper@2.1`/`3.0`)으로 전환.

### (2) `E70Q10Compositor` — `DEVICE` 합성기 (GLES2 병목 제거 핵심)
- **`validateDisplay()` 수용 조건:**
  - 포맷: `RGBA_8888`, `RGBX_8888`, `BGRA_8888`, `RGB_565`
  - 변환: `0`, `ROT_90`, `ROT_180`, `ROT_270` / 블렌드: `NONE`, `PREMULTIPLIED`, `COVERAGE`, `planeAlpha`, `SOLID_COLOR` / 스케일: 1:1 기본
  - 조건을 만족하는 모든 레이어를 `HWC2::Composition::Device` (또는 `SolidColor`)로 지정.
- **`presentDisplay()` 동작:**
  1. 레이어 `acquireFence` 대기 후 `IMapper`로 CPU 가상 주소 lock
  2. **화면 전체 dirty rect 자동 계산:** `dirty = ⋃(변경 레이어의 surfaceDamage → screen 좌표) ∪ ⋃(이전 프레임 대비 이동/삭제/Z변경 레이어의 구·신 displayFrame)` (닫힌 팝업/이동 윈도우 잔상 방지)
  3. **Dirty rect 영역만 합성:**
     - **Fast Path 1 (단일 불투명 레이어):** NEON(`vld4`/`vst1`) RGBA8888→RGB565 직변환 또는 `libpxp` DMA(회전 필요 시)
     - **Fast Path 2 (다중 레이어):** scanline 단위 32비트 임시 라인 버퍼에 NEON Porter-Duff `SRC_OVER` 합성 후 RGB565 `fb0` 페이지 출력
     - **예외적 `CLIENT` 레이어 존재 시:** `clientTarget`(Mesa `swrast`) 버퍼를 동일하게 `fb0`에 복사해 호환성 보장
  4. `EpdcEngine::postPage(pageIdx, dirtyRect, mergedEinkPolicy)` 호출 및 `presentFence` / `releaseFence` 반환

### (3) RIDI 커스텀 훅 3종의 Treble/HWC2 전환 매핑

| 현재 Android 8.0 커스텀 훅 | HWC 2.1 전환 설계 | `frameworks/native` 패치 축소 효과 |
|---|---|---|
| **① `setFramebufferTargetDamage()`** (`SurfaceFlinger_hwc1` → `HWC_FRAMEBUFFER_TARGET.surfaceDamage` → `reserved_proc[4]`) | **`DEVICE` 합성 시 HWC2 내부에서 자동 계산** (`CLIENT` 시 표준 `setClientTarget` damage 사용) | **패치 완전 삭제 가능** |
| **② 슬립 오버레이 3종** (`ISurfaceComposer` → `HWComposer_hwc1` → `ridi_eink.h` `reserved_proc[1..2]`) | `composer@2.1-service` 프로세스 내 **`vendor.ridi.eink@1.0::IEinkControl` HIDL 인터페이스** 추가 (`submitSleepOverlay()`, `cancelSleepOverlay()`, `getSleepSubmitSequence()`). SystemUI/PhoneWindowManager가 직접 호출 | **`ISurfaceComposer` ABI 패치 완전 삭제 가능** |
| **③ 프레임별 `mEinkUpdateMode`** (`Surface` → `BufferItem` → `Layer` → `HWComposer_hwc1::setEinkUpdateMode` → `reserved_proc[0]`) | `Surface`→`BufferItem`→`Layer` 전달은 유지하되 `SurfaceFlinger`가 `IEinkControl::setLayerEinkMode(display, layer, mode)`로 전달 | HWC1 전용 코드 제거, HWC2 단일 호출로 단순화 |

### (4) EGL/GLES2 백엔드 (Android 10 `RenderEngine` 통과 조건)
- 시스템 EGL로 이미 포팅된 **Mesa `swrast` (`E70Q10_GRAPHICS_BACKEND=mesa`)**를 배치해 `SurfaceFlinger::RenderEngine`이 유효한 GLES 2.0 컨텍스트를 생성할 수 있게 함.
- 일반 앱은 `ro.ridi.eink_mode=true`로 HWUI 비활성화(CPU Skia 유지), `SurfaceFlinger`는 HWC 2.1이 일반 레이어를 전부 `DEVICE`로 처리해 **실제 구동 중 GLES2 드로우 경로가 거의 호출되지 않도록** 유지.

---

## 4. Android 10 진입 시 추가 선행 과제

1. **커널 4.9.17 보강 (가장 큰 비-그래픽 리스크):**
   - 현재 `e70q10_defconfig`에 Android 10 필수 옵션(**`CONFIG_BPF_SYSCALL`, `CONFIG_CGROUP_BPF`, `CONFIG_NET_CLS_BPF`, `CONFIG_MEMCG`, `CONFIG_PSI`**)이 빠져 있음.
   - **방안 A:** `kernel_imx` 4.9.17에 AOSP `android-4.9-q` 공통 커널의 eBPF / `binder` / `cgroup` / `selinux` 패치 백포트 (E70Q10 드라이버 유지 측면에서 유리)
   - **방안 B:** NXP `imx_4.14.98_2.0.0_ga` 커널로 E70Q10 DTS + EPDC/`cyttsp5`/PMIC/조명/`8189fs.ko` 재포팅
2. **System-as-Root (SAR) & 부트로더 `cmdline` 240바이트 제한:**
   - `BoardConfig.mk`의 `ntx_prebooti` 500바이트 버퍼(`BOARD_BOOTLOADER_CMDLINE_LIMIT := 240`) 제약을 지키면서 Android 10 2-stage init / `first_stage_mount` 구성 맞춤.
3. **APEX & 비동적 파티션:**
   - eMMC 파티션 유지를 위해 `BOARD_USE_DYNAMIC_PARTITIONS` 미사용, `TARGET_FLATTEN_APEX := true` 설정 (loop device / `dm-verity` 오버헤드 절감).
4. **호스트/툴체인 & WebView:**
   - Android 10은 Python 3 + 최신 Clang(Soong) 기반이라 Ubuntu 24.04 호스트 호환성이 개선됨.
   - Android 10 진입 후 Chromium **M139+** WebView 빌드·탑재 가능.

---

## 5. 권장 단계별 실행 로드맵

| 단계 | 작업 환경 | 목표 및 완료 기준 |
|---|---|---|
| **Stage 0** | 현재 Android 8.0 | 현재 8.0 롬 안정화 완료 후 로컬 변경분(`0001~0011` 등) 커밋·체크포인트 고정 |
| **Stage 1** *(선택: 단기 안정판)* | **Android 8.1 (`r81`)** | Part 1 체크리스트대로 8.1 Go 이식 완료 (HWC1+AGL 유지) |
| **Stage 2** *(Android 10 선행 핵심)* | **현 Android 8.0 (또는 8.1)** | `libe70q10_epdc` 추출 → 커스텀 `composer@2.1` + `E70Q10Compositor(DEVICE)` + `vendor.ridi.eink@1.0` 구현 → **`TARGET_USES_HWC2 := true` + `E70Q10_GRAPHICS_BACKEND=mesa` 조합으로 실기기 100% 정상 동작 & 프레임 지연 측정 검증** (`SurfaceFlinger_hwc1` 및 `libagl` 의존성 완전 제거) |
| **Stage 3** | **Android 10 Go (`API 29`)** | 커널 4.9 eBPF/cgroup 보강 → Stage 2에서 검증된 `composer@2.1` + `libe70q10_epdc` 이식 → `frameworks/base`·`Settings` 등 RIDI 패치 재적용 → Chromium M139+ WebView 연동 |

> **핵심 전략:** Android 10 트리를 올리면서 동시에 HWC2를 디버깅하면 원인이 섞여 난이도가 폭증합니다. **Stage 2(현 Android 8.0/8.1에서 HWC 2.1 전환 및 실기기 검증)**를 먼저 끝낸 뒤 Android 10으로 넘어가는 것을 권장합니다.
