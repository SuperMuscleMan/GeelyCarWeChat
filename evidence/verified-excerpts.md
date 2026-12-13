# 实车关键证据（摘录）

来源：2026-12-13 会话中的探针截图、双键日志、RC1 日志与音频快照。仅保留与结论直接有关的字段；原始资料另存。不是新实车测试。

## 按键

```
BINDER key=200231 DOWN
BINDER key=200231 UP
BROADCAST key=200231 action=0
```

DIAG 七组 DOWN→UP：200082/4757ms，119/2365ms，200082/1781ms，200082/2134ms，119/2452ms，200082/1964ms，119/1928ms。此前六组：200082/5521,6427,6793ms；119/5820,6519,7074ms。

## RC1

```
15:26:37.987 LONG accepted; checking parked state
15:26:38.056 VehicleReader: P gear and fresh zero speed
15:26:38.059 BLOCK: audio busy/unknown
15:29:19.115 DISPATCH CANCEL (1,3)
15:29:19.117 NATIVE DISPATCH returned (not proof of recognition/release)
```

## 音频

15:35 快照：AUDIO_MODE_NORMAL、无通话、单一 VOICE_RECOGNITION 录音（DuerOS），微信无活动录音或焦点。快照晚于 BLOCK，不能确定每次拒绝的具体分支。历史微信两个录音轨道已释放。dumpsys audio 抛出 ArrayIndexOutOfBoundsException，不能依赖缺失字段。
