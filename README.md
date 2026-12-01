# RIDI Paper Pro (E70Q10) Android 8.0 Custom ROM Patches

리디페이퍼 프로(`e70q10`, i.MX6SL 싱글 코어 Cortex-A9 / 1GB RAM / E-Ink)용 Android 8.0 커스텀 롬 최적화 및 기능 개선 패치 모음입니다.

---
## 주요 개선 사항 요약
    
1. **스토리지·파티션 및 부팅 안정화** (`0002`, `0003`, `0004`, `0008`, `0009`)
- `mmcblk0` eMMC 실제 파티션 매핑(`system=p5`, `cache=p6`, `data=p7`, `vendor=p8`) 및 불필요한 `mmcblk1` sysfs 튜닝 제거
- 부팅 시 `audioserver` 스핀락 방지 및 빌드 스크립트(`signing_rescue`) 예외 처리 보완
- 런처(`PAPER Home`) Direct Boot 대응(`directBootAware` + Device-Protected Storage 적용 + `ACTION_USER_UNLOCKED` 앱 목록 재로딩)
- `system`/`vendor` 빌드 지문 불일치 경고 팝업 억제

2. **성능·메모리·전력·네트워크 최적화** (`0001`, `0005`, `0006`, `0007`, `0010`)
- **CPU / I/O**: `interactive` 거버너 튜닝(`hispeed_freq 996MHz`, `go_hispeed_load 80`, `io_is_busy 1`), `early-suspend` 시 `396MHz` 고정으로 대기 전력 절감, `deadline` I/O 스케줄러 및 `512KB` read-ahead 적용
- **메모리 / ZRAM**: 512MB ZRAM 구성(`page-cluster 0`, `swappiness 80`), KSM 비활성화, LMK minfree 및 Dalvik 힙/동시 GC 최적화
- **네트워크 / Doze / UI**: TCP 버퍼 및 재사용(`tcp_tw_reuse`, `tcp_sack`), DNS 캐시 확대, `logd` 64KB 축소, Wi-Fi 스캔 주기 연장(300s), HWUI 글리프 캐시 및 Doze 유휴 진입 단축, 터치 캘리브레이션(`cyttsp5_mt.idc`) 최적화

3. **E-Ink 리프레시 엔진 및 웨이브폼 개선** (`0011`)
- **드라이버 레벨 자동 전체 새로고침**: `gralloc.imx6.so` (`epdc_refresh`)에서 화면 변경 분포(Span ≥ 25%, 변경 픽셀 ≥ 3%)를 감지해 페이지 전환 프레임 자체를 즉시 `UPDATE_MODE_FULL`로 1회 갱신 (지연·이중 깜빡임·이전 페이지 노출 제거)
- **EPDC `EBUSY` 누락 방지**: `panel_cleanup` 시 최대 150ms 재시도 및 `epdc_pending_cleanup` 보류 재실행으로 새로고침 유실 차단
- **입력 스레드 데드락(먹통) 해결**: `PhoneWindowManager`에서 동기 SurfaceFlinger 바인더 폴링 제거 및 `wait_for_complete` 블로킹 해제로 물리 버튼 입력 시 프리징 완전 해결
- **4가지 새로고침 웨이브폼 선택**: `GC16`, `REAGL`, `REAGLD`, `GL16` 지원
- **내비게이션 바 빠른 새로고침 팝업**: 내비게이션 바 버튼으로 즉시 전체 새로고침 및 주기/방식 설정 가능

4. **물리 버튼 커스터마이징 및 사용자 편의 기능** (`0011`)
- **설정 > 기기 > 물리 버튼 설정** (별도 액티비티 전환 없는 인라인 UI):
  - **우측 퀵 버튼 (`F1`)**: 짧게 누름 / 두 번 누름 / 길게 누름 동작 각각 지정
  - **페이지 넘김 물리 버튼**: 동작 방식(`기본 페이지 키` / `볼륨 키` / `화면 좌·우 터치 에뮬레이션`), 상·하 반전, 화면 회전 자동 보정(180°/270°), 길게 누름 동작, 상·하 동시 누름 동작 지정
  - **전원 버튼**: 두 번 누름 동작 지정
  - **지원 동작**: 사용 안 함, 뒤로가기, 홈으로 이동, 최근 앱 목록, 빠른 설정 패널, 전체 화면 새로고침(GC16), 프론트라이트 토글, 화면 회전 토글, 스크린샷, 전원 메뉴
- **가장자리 프론트라이트 제스처**: 화면 좌측 모서리 드래그로 밝기, 우측 모서리 드래그로 색온도 즉시 조절
- **자동 전원 끄기 / 슬립 화면**: 설정 시간 경과 시 자동 종료 및 슬립 화면 커스텀 지원
- **E-Ink 전용 키보드 최적화**: `LatinIME` 흑백 고대비 테마 및 키 팝업/애니메이션 제거
- **설치된 앱 속도 최적화**: **설정 > 기기 > 설치된 앱 속도 최적화** 메뉴에서 사용자 앱을 `speed` (`dex2oat` 실패 시 `speed-profile` 자동 폴백)로 AOT 사전 컴파일

## 패치 파일 목록 (`patches/`)

| 번호 | 패치 파일 | 내용 |
| :--- | :--- | :--- |
| `0001` | `0001-tune-e70q10-expand-zram-to-512MB-optimize-cpu-govern.patch` | ZRAM 512MB 확장, CPU `interactive` 거버너, `deadline` 스케줄러, 불필요 서비스 중지 |
| `0002` | `0002-fix-e70q10-switch-root-system-vendor-data-fstab-and-.patch` | `fstab` 및 `early-init` 대기 대상을 `mmcblk1` → `mmcblk0`으로 변경 |
| `0003` | `0003-fix-e70q10-map-exact-eMMC-partitions-in-fstab-system.patch` | eMMC 정확한 파티션 매핑 (`system=p5`, `vendor=p8`, `data=p7`, `cache=p6`) |
| `0004` | `0004-fix-e70q10-remove-mmcblk1-sysfs-queue-tuning-from-in.patch` | `init.E70Q10.rc`에서 `mmcblk1` sysfs 큐 튜닝 제거 |
| `0005` | `0005-tune-e70q10-optimize-dalvik-heap-dex2oat-single-core.patch` | Dalvik 힙/싱글 코어 `dex2oat` 최적화, `early-suspend` CPU 클럭 제한, LMK 조정 |
| `0006` | `0006-tune-e70q10-add-network-buffer-tuning-reduce-logd-si.patch` | 네트워크 버퍼 튜닝, `logd` 64KB 축소, Wi-Fi 스캔 간격 300초 연장 |
| `0007` | `0007-tune-e70q10-set-page-cluster-0-for-zram-optimize-dir.patch` | ZRAM `page-cluster 0`, dirty ratio, `hispeed_delay`, Dalvik 동시 GC 조정 |
| `0008` | `0008-fix-e70q10-keep-audioserver-running-on-boot-to-preve.patch` | 부팅 시 `audioserver` 유지로 오디오 서비스 스핀락 방지 |
| `0009` | `0009-fix-e70q10-guard-signing_rescue-when-signing_runti.patch` | `build_android8.sh` 내 `signing_rescue` 실행 가드 추가 |
| `0010` | `0010-tune-e70q10-apply-safe-touch-glyph-doze-and-tcp-opt.patch` | 터치 캘리브레이션, HWUI 글리프/DNS 캐시, Doze 및 TCP 파라미터 최적화 |
| `0011` | `0011-feat-e70q10-add-os-level-auto-full-refresh-counter-a.patch` | E-Ink 자동 리프레시(`gralloc.imx6`), 웨이브폼 4종, 물리 버튼 커스텀, 가장자리 조명, Direct Boot 런처 수정, 앱 AOT 최적화 메뉴 |
