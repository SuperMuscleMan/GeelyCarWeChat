package l6;

/** In-process core only. All calls must run on the same serial owner (Android main looper).
 * Never binds or intercepts OEM services itself. A verified non-conflicting gesture and trusted, fresh
 * vehicle/audio/session state provider are mandatory. Unknown state fails closed. */
public final class L6VoiceKeyAdapter {
    public static final int STAR_KEY = 119;
    public static final long MIN_HOLD_MS = 1500, MAX_HOLD_MS = 5000;
    public enum Event { DOWN, UP, CANCEL }
    public enum State { DISABLED, IDLE, PRESSED, AWAIT_RELEASE, FAULT }
    public enum Result { IGNORED, TRACKING, BLOCKED, DISPATCHED, FAULT }
    public enum Status { YES, NO, UNKNOWN }
    public interface Clock { long elapsedMillis(); }
    public interface NativeVoice { boolean dispatchMessageKey() throws Exception; }
    public interface Guard { Snapshot read(); }
    public static final class Snapshot {
        public final long observedAt;
        public final Status parked, authorizedRoute, accountReady, oemIdle, audioIdle, nativeReady;
        public Snapshot(long at, Status parked, Status route, Status account, Status oem,
                        Status audio, Status ready) {
            this.observedAt=at; this.parked=parked; this.authorizedRoute=route;
            this.accountReady=account; this.oemIdle=oem; this.audioIdle=audio; this.nativeReady=ready;
        }
        boolean fresh(long now) { return observedAt>=0 && now>=observedAt && now-observedAt<=500; }
        boolean canStart(long now) {
            return fresh(now) && parked==Status.YES && authorizedRoute==Status.YES &&
                accountReady==Status.YES && oemIdle==Status.YES && audioIdle==Status.YES && nativeReady==Status.YES;
        }
    }
    private final Clock clock; private final Guard guard; private final NativeVoice voice;
    private final Thread owner=Thread.currentThread();
    private State state=State.DISABLED;
    private long downAt=-1, lastUp=-1;
    private boolean pendingAudio;
    private long sessionToken;
    public L6VoiceKeyAdapter(Clock clock, Guard guard, NativeVoice voice) {
        this.clock=java.util.Objects.requireNonNull(clock); this.guard=java.util.Objects.requireNonNull(guard);
        this.voice=java.util.Objects.requireNonNull(voice);
    }
    private void checkThread() { if(Thread.currentThread()!=owner) throw new IllegalStateException("serial owner required"); }
    public State state() { checkThread(); return state; }
    private Snapshot safeRead() { try { return guard.read(); } catch(RuntimeException e) { return null; } }
    // User opt-in, only after trusted provider is wired. authorizedRoute means
    // passive star gesture verified on the current OEM configuration, not exclusive interception. No auto-enable on reconnect.
    public boolean enable() { checkThread();
        if(state==State.IDLE) return true;
        if(state!=State.DISABLED || pendingAudio) return false;
        Snapshot s=safeRead(); if(s==null || !s.canStart(clock.elapsedMillis())) return false;
        state=State.IDLE; downAt=-1; lastUp=-1; return true;
    }
    public void disable() { checkThread(); downAt=-1; lastUp=-1; state=State.DISABLED; }
    public void onDisconnect() { disable(); }
    // Call only on the native session-ended event, with independent evidence that mic/focus are idle.
    // A closed overlay or a timeout alone is not release evidence.
    public long pendingSessionToken() { checkThread(); return pendingAudio?sessionToken:0; }
    public boolean onNativeSessionEnded(long completedToken) { checkThread();
        if(!pendingAudio || completedToken!=sessionToken) return false;
        Snapshot s=safeRead(); long now=clock.elapsedMillis();
        if(s==null || !s.fresh(now) || s.audioIdle!=Status.YES) return false;
        pendingAudio=false;
        if(state==State.AWAIT_RELEASE) state=s.canStart(now)?State.IDLE:State.DISABLED;
        // FAULT remains latched until explicit disable+enable; never retry automatically.
        return true;
    }
    public Result onKey(int code, Event event) { checkThread();
        if(code!=STAR_KEY || event==null || state==State.DISABLED || state==State.FAULT || state==State.AWAIT_RELEASE) return Result.IGNORED;
        long now=clock.elapsedMillis();
        if(event==Event.CANCEL) { downAt=-1; state=State.IDLE; return Result.IGNORED; }
        Snapshot s=safeRead();
        if(s==null || !s.canStart(now)) { disable(); return Result.BLOCKED; }
        if(event==Event.DOWN) {
            if(state==State.PRESSED) { if(now<downAt || now-downAt>MAX_HOLD_MS) { disable(); return Result.BLOCKED; } return Result.IGNORED; }
            downAt=now; state=State.PRESSED; return Result.TRACKING;
        }
        if(state!=State.PRESSED) return Result.IGNORED;
        long duration=now-downAt; downAt=-1; state=State.IDLE;
        if(duration<MIN_HOLD_MS || duration>MAX_HOLD_MS || (lastUp>=0 && (now<lastUp || now-lastUp<350))) return Result.IGNORED;
        lastUp=now;
        // Set pending before calling the native code: reentrant events cannot launch a second session.
        sessionToken++; pendingAudio=true; state=State.AWAIT_RELEASE;
        try {
            if(voice.dispatchMessageKey()) return Result.DISPATCHED;
        } catch(Exception | LinkageError e) { /* no retry: dispatch might have partially succeeded */ }
        state=State.FAULT; return Result.FAULT;
    }
}
