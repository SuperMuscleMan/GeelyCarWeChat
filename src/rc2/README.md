# L6 G733 车载微信 V3 RC2 — 音频兼容候选版
2026-12-13。基线为真实 RC1 APK；保留 V3 双键适配。仅停车、隔离环境、测试账号使用。非最终道路部署版，原 Hook 未完整安全审计。

## 变更与证据
- `l6_audio_block.txt` 15:35 快照：唯一活跃录音为 DuerOS UID10100 / PID3856，session1977，source6（L3300–3316、L3916、L5833–5836），音频模式 NORMAL（L206），历史微信 source7 录音释放见 L6012–6016、L6051–6055。快照不证明每次 RC1 拒绝分支相同。
- RC1 `getActiveRecordingConfigurations().isEmpty()` 改为 `AudioGuard.confirmAllowed`：麦克风未静音，列表非 null，允许空列表，或恰好一个 client/effective source 均为 6（VOICE_RECOGNITION）的配置。其他来源、多客户端、异常、未知/空对象均拒绝。source6 不证明助手空闲，也不识别真实包名；仍由原生微信和 OEM 音频策略决定资源申请结果，不新增录音、不请求焦点、不停用 DuerOS、不放宽系统权限。此规则可能拒绝其他正常录音配置；实际 G733 应用 UID 返回值尚未验证。没有实现独立的 OEM 主动会话判断或原生拒绝/静音回调改造。
- 保留 NORMAL mode、native fKp、会话一致性、取消后的 view/录音/focus 检查、登录、悬浮窗、事件时间与防重、真实 P 挡和零车速。对音频服务缺失、非 NORMAL mode、麦克风静音、录音列表不可用、多录音客户端、client/effective source、上一取消窗口仍活跃、微信录音标记未释放分别输出日志。查询异常记录并拒绝。未改变原生录音申请及释放函数。
- 119 长按松开 -> (1,2)；200082 -> (1,3)，保持1500–8000ms。左下角只在原生交互窗口存在时取消，不是第二个唤醒键。
- 行车免手持语音仍是目标，但未验证旧版微信的原厂驾驶分心限制、未知速度默认行为、音频优先级及原生 UI。未解除停车门控，不伪造车速、不修改 distraction optimized 声明。待受控验证后再确定方案。

## Review / 验证
- 61 条实际 classes3.dex 指令解释器 mock 测试，已对最终签名 APK 重跑通过；47 条既有用例 + 14 条新用例，包括 source6、未知/冲突录音、mute、query exception、重复会话及精确日志。不是 ART 或车机实测。
- classes3.dex 共9类28方法。RC1/RC2 非签名 ZIP 条目内容仅 classes3.dex 改变，三份 DEX SHA1/Adler32 通过，ZIP CRC、stored entry 4字节对齐、V1 jarsigner、V2 自编签名密码学校验通过。官方 apksigner/ART 不可用。证书自签名，同 RC1；不能证明原第三方 Hook 安全。
- APK SHA256: 573560e9e784887b74fdbb7f09a3541b39f1bfdbbf5928c00c9a91a970a75c56
- 证书 SHA256: 398ca39acc8ea05dd9e6a68cceffcb44f407b73059d299b26207f5614283a90c

## 重建
`python3 build_final.py wechat_car_L6_V3_RC1.apk unsigned.apk`；`python3 test_dex.py unsigned.apk`。使用官方 zipalign/apksigner 与自己的证书签名；原私钥不提供。随包仅新增模块的构建脚本、测试解释器、签名脚本、报告，不含腾讯原业务源代码。

## 实车测试
同签名尝试覆盖安装，不清除数据。查看 `appops get com.tencent.mm SYSTEM_ALERT_WINDOW` 确认已有权限，未授权则勿强行使用不可信 APK。停车 P 挡，确认语音助手没有主动会话或通话；星号长按2秒松开，左下角长按2秒取消，再星号长按2秒。确认 DuerOS、原车短按、360、HiCar、媒体和原车安全提示无影响。日志：`logcat -d -v threadtime -s L6V3:V AndroidRuntime:E > /sdcard/l6_v3_rc2.txt`。预期 RC2 START、AUDIO: one VOICE_RECOGNITION client、DISPATCH CONFIRM、DISPATCH CANCEL。若 BLOCK 按实际分支定位，不绕过。若异常停止微信并恢复同签名 RC1/DIAG。还需实测确认录音不被静音、微信识别结果和焦点释放。

参考： https://developer.android.com/reference/android/media/AudioRecordingConfiguration ; https://developer.android.com/media/platform/sharing-audio-input
