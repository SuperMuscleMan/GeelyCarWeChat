package l6;
import java.util.Objects;
/** Passive parked-test core. Serial owner only. No Android service interception. */
public final class L6VoiceKeyAdapter {
 public static final int STAR=119, MENU_CANDIDATE=200082;
 public static final long MIN_HOLD=1500, MAX_HOLD=5000, DEBOUNCE=350, MAX_AGE=500;
 public enum Action { CONFIRM, CANCEL }
 public enum Event { DOWN, UP, CANCEL }
 public enum Status { YES, NO, UNKNOWN }
 public enum Session { IDLE, ACTIVE, UNKNOWN }
 public enum State { DISABLED, READY, WAIT_SETTLED, FAULT }
 public enum Result { IGNORED, TRACKING, BLOCKED, DISPATCHED, FAULT }
 public interface Clock { long elapsedMillis(); }
 public interface Guard { Snapshot read(); }
 public interface NativeVoice { boolean dispatch(Action action) throws Exception; }
 public static final class Snapshot {
  public final long at; public final Status parked, mappingVerified, account, oemIdle, nativeReady, audioIdle, ownAudioOrIdle, confirmAllowed, cancelAllowed; public final Session session; public final long nativeSessionId;
  public Snapshot(long at,Status parked,Status mappingVerified,Status account,Status oemIdle,Status nativeReady,Status audioIdle,Status ownAudioOrIdle,Status confirmAllowed,Status cancelAllowed,Session session,long nativeSessionId){this.at=at;this.parked=parked;this.mappingVerified=mappingVerified;this.account=account;this.oemIdle=oemIdle;this.nativeReady=nativeReady;this.audioIdle=audioIdle;this.ownAudioOrIdle=ownAudioOrIdle;this.confirmAllowed=confirmAllowed;this.cancelAllowed=cancelAllowed;this.session=session;this.nativeSessionId=nativeSessionId;}
  boolean base(long now){return at>=0&&now>=at&&now-at<=MAX_AGE&&parked==Status.YES&&mappingVerified==Status.YES&&account==Status.YES&&oemIdle==Status.YES&&nativeReady==Status.YES;}
  boolean safe(long now){return base(now)&&((session==Session.IDLE&&nativeSessionId==0&&audioIdle==Status.YES)||(session==Session.ACTIVE&&nativeSessionId>0&&ownAudioOrIdle==Status.YES));}
  boolean allows(Action a,long now){if(!safe(now))return false;return a==Action.CONFIRM?confirmAllowed==Status.YES:session==Session.ACTIVE&&cancelAllowed==Status.YES;}
 }
 private final Clock clock; private final Guard guard; private final NativeVoice voice; private final Thread owner=Thread.currentThread();
 private State state=State.DISABLED; private int pressed=-1; private long down=-1,lastDispatch=-1,pressSession=-1,token=0;private Action pendingAction; private boolean pending;
 public L6VoiceKeyAdapter(Clock c,Guard g,NativeVoice v){clock=Objects.requireNonNull(c);guard=Objects.requireNonNull(g);voice=Objects.requireNonNull(v);}
 private void owner(){if(Thread.currentThread()!=owner)throw new IllegalStateException("serial owner required");}
 private Snapshot read(){try{return guard.read();}catch(RuntimeException e){return null;}}
 private void clearPress(){pressed=-1;down=-1;pressSession=-1;}
 public State state(){owner();return state;}
 public long pendingToken(){owner();return pending?token:0;}
 public boolean enable(){owner();if(state==State.READY)return true;if(state!=State.DISABLED||pending)return false;Snapshot s=read();if(s==null||!s.safe(clock.elapsedMillis()))return false;state=State.READY;clearPress();return true;}
 public void disable(){owner();clearPress();state=State.DISABLED;}
 public void disconnect(){disable();}
 // Must come from a correlated native transition callback, not a timer or overlay visibility.
 // For CANCEL require idle session AND independently observed mic/focus release.
 public boolean onNativeActionSettled(long t){owner();if(!pending||t!=token)return false;Snapshot s=read();if(s==null||!s.safe(clock.elapsedMillis()))return false;if(pendingAction==Action.CANCEL&&s.session!=Session.IDLE)return false;pending=false;pendingAction=null;if(state==State.WAIT_SETTLED)state=State.READY;return true;}
 public Result onKey(int code,Event e){owner();if((code!=STAR&&code!=MENU_CANDIDATE)||e==null||state!=State.READY)return Result.IGNORED;long now=clock.elapsedMillis();Action a=code==STAR?Action.CONFIRM:Action.CANCEL;
  if(e==Event.CANCEL){clearPress();return Result.IGNORED;}
  Snapshot s=read();if(s==null||!s.allows(a,now)){clearPress();return Result.BLOCKED;}
  if(e==Event.DOWN){if(pressed!=-1){if(pressed!=code||now<down||now-down>MAX_HOLD){clearPress();return Result.BLOCKED;}return Result.IGNORED;}pressed=code;down=now;pressSession=s.nativeSessionId;return Result.TRACKING;}
  if(pressed!=code){clearPress();return Result.IGNORED;}long duration=now-down;long expectedSession=pressSession;clearPress();
  if(s.nativeSessionId!=expectedSession||duration<MIN_HOLD||duration>MAX_HOLD||(lastDispatch>=0&&(now<lastDispatch||now-lastDispatch<DEBOUNCE)))return Result.IGNORED;
  lastDispatch=now;pending=true;pendingAction=a;token++;state=State.WAIT_SETTLED;
  try{if(voice.dispatch(a))return Result.DISPATCHED;}catch(Exception|LinkageError ex){/* may have partially dispatched; fail closed */}
  state=State.FAULT;return Result.FAULT;
 }
}
