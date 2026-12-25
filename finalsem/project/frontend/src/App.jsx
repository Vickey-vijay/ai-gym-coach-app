import { useEffect, useRef, useState } from "react";

const EMPTY_PROFILE = {
  age: "",
  height_cm: "",
  weight_kg: "",
  goal: "general_fitness",
  experience: "beginner",
  equipment: ["Bodyweight"],
  limitations: "",
};

const EQUIPMENT_OPTIONS = [
  "Bodyweight",
  "Dumbbells",
  "Barbell",
  "Cable machine",
  "Resistance bands",
  "Full gym",
];

const GOALS = [
  ["muscle_gain", "Build muscle"],
  ["fat_loss", "Lose fat"],
  ["general_fitness", "General fitness"],
  ["strength", "Build strength"],
];

const EXPERIENCE = [
  ["beginner", "Beginner"],
  ["intermediate", "Intermediate"],
  ["advanced", "Advanced"],
];

function CoachMark() {
  return (
    <svg aria-hidden="true" className="coach-mark" viewBox="0 0 40 40" fill="none">
      <path d="M8 14v12M13 10v20M27 10v20M32 14v12M13 20h14" />
    </svg>
  );
}

function ExerciseImage({ exercise, compact = false }) {
  return (
    <figure className={"exercise-image" + (compact ? " exercise-image-compact" : "")}>
      <img src={`/exercises/${exercise.id}.png`} alt={`${exercise.name} movement reference`} loading="lazy" />
      {!compact && <figcaption>{exercise.name}</figcaption>}
    </figure>
  );
}

function RoutineTable({ routine, library }) {
  if (!routine?.days?.length) return null;
  const byId = Object.fromEntries(library.map((exercise) => [exercise.id, exercise]));
  return (
    <section className="routine-view" aria-label="Structured workout routine">
      <div className="routine-heading">
        <span className="eyebrow">YOUR PLAN</span>
        <span>{routine.days.length} training day{routine.days.length === 1 ? "" : "s"}</span>
      </div>
      {routine.days.map((day, index) => (
        <div className="routine-day" key={`${day.day}-${index}`}>
          <h3>{day.day}</h3>
          <div className="routine-table-wrap">
            <table className="routine-table">
              <thead>
                <tr><th>Exercise</th><th>Sets × reps</th><th>Rest</th></tr>
              </thead>
              <tbody>
                {day.exercises.map((exercise, exerciseIndex) => {
                  const item = byId[exercise.exercise_id];
                  return (
                    <tr key={`${exercise.exercise_id}-${exerciseIndex}`}>
                      <td>
                        <div className="routine-exercise">
                          {item && <ExerciseImage exercise={item} compact />}
                          <span>{exercise.name}</span>
                        </div>
                      </td>
                      <td>{exercise.sets} × {exercise.reps}</td>
                      <td>{exercise.rest_seconds ? `${exercise.rest_seconds}s` : "As needed"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      ))}
    </section>
  );
}

function ChatMessage({ message, library, onSpeak, speaking, canSpeak }) {
  const isCoach = message.role === "assistant";
  const rowClass = isCoach ? "message-row-coach" : "message-row-user";
  const bubbleClass = isCoach ? "coach-bubble" : "user-bubble";
  const byId = Object.fromEntries(library.map((exercise) => [exercise.id, exercise]));
  const mentionedExercises = (message.exerciseIds || []).map((id) => byId[id]).filter(Boolean);

  return (
    <article className={"message-row " + rowClass}>
      <div className="message-ident">{isCoach ? "COACH" : "YOU"}</div>
      <div className={"message-bubble " + bubbleClass}>{message.content}</div>
      {isCoach && (
        <>
          <div className="exercise-gallery">
            {mentionedExercises.map((exercise) => <ExerciseImage key={exercise.id} exercise={exercise} />)}
          </div>
          <RoutineTable routine={message.routine} library={library} />
          {message.content && canSpeak && (
            <button className="text-button speech-button" type="button" onClick={() => onSpeak(message.content)}>
              {speaking ? "Stop reading" : "Read aloud"}
            </button>
          )}
        </>
      )}
    </article>
  );
}

function ProfileForm({ profile, onSave, onDelete, isSaving, error }) {
  const [draft, setDraft] = useState(profile || EMPTY_PROFILE);
  const [consent, setConsent] = useState(false);

  useEffect(() => setDraft(profile || EMPTY_PROFILE), [profile]);

  function changeField(event) {
    const { name, value } = event.target;
    setDraft((current) => ({ ...current, [name]: value }));
  }

  function toggleEquipment(option) {
    setDraft((current) => {
      if (current.equipment.includes(option) && current.equipment.length === 1) return current;
      return {
        ...current,
        equipment: current.equipment.includes(option)
          ? current.equipment.filter((item) => item !== option)
          : [...current.equipment, option],
      };
    });
  }

  function submit(event) {
    event.preventDefault();
    onSave({
      ...draft,
      age: Number(draft.age),
      height_cm: Number(draft.height_cm),
      weight_kg: Number(draft.weight_kg),
      equipment: draft.equipment,
    });
  }

  return (
    <section className="profile-panel" aria-labelledby="profile-title">
      <p className="eyebrow">YOUR TRAINING DETAILS</p>
      <h2 id="profile-title">A plan that fits your starting point.</h2>
      <p className="profile-intro">Save your basics once, then edit them whenever your goals or equipment change.</p>
      <form className="profile-form" onSubmit={submit}>
        <div className="profile-grid">
          <label>Age
            <input name="age" type="number" min="13" max="110" value={draft.age} onChange={changeField} required />
          </label>
          <label>Height (cm)
            <input name="height_cm" type="number" min="90" max="230" step="0.1" value={draft.height_cm} onChange={changeField} required />
          </label>
          <label>Weight (kg)
            <input name="weight_kg" type="number" min="25" max="350" step="0.1" value={draft.weight_kg} onChange={changeField} required />
          </label>
          <label>Main goal
            <select name="goal" value={draft.goal} onChange={changeField}>
              {GOALS.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <label>Experience
            <select name="experience" value={draft.experience} onChange={changeField}>
              {EXPERIENCE.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
        </div>

        <fieldset className="equipment-fieldset">
          <legend>Equipment you can use</legend>
          <div className="equipment-options">
            {EQUIPMENT_OPTIONS.map((option) => (
              <label className="check-option" key={option}>
                <input type="checkbox" checked={draft.equipment.includes(option)} onChange={() => toggleEquipment(option)} />
                <span>{option}</span>
              </label>
            ))}
          </div>
        </fieldset>

        <label className="limitations-label">Injuries or movement limitations (optional)
          <textarea name="limitations" rows={3} maxLength={500} value={draft.limitations} onChange={changeField} placeholder="Share anything that affects exercise choices." />
        </label>

        <div className="privacy-box">
          <p>Your profile is saved in a local SQLite file on this computer. When you chat, these details are included in the request sent to Google Gemini to personalize the reply. Avoid adding details you do not want to share.</p>
          <label className="consent-option">
            <input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} required />
            <span>I understand and agree to this use of my profile.</span>
          </label>
        </div>

        {error && <p className="form-error" role="alert">{error}</p>}
        <div className="form-actions">
          <button className="send-button" type="submit" disabled={isSaving || !consent}>
            <span>{isSaving ? "SAVING" : profile ? "SAVE CHANGES" : "SAVE PROFILE"}</span><span aria-hidden="true">→</span>
          </button>
          {profile && <button className="text-button delete-profile" type="button" onClick={onDelete}>Delete profile</button>}
        </div>
      </form>
    </section>
  );
}

export default function App() {
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [failedRequest, setFailedRequest] = useState(null);
  const [profile, setProfile] = useState(null);
  const [profileLoaded, setProfileLoaded] = useState(false);
  const [profileSaving, setProfileSaving] = useState(false);
  const [profileError, setProfileError] = useState("");
  const [activeView, setActiveView] = useState("coach");
  const [library, setLibrary] = useState([]);
  const [voiceStatus, setVoiceStatus] = useState("");
  const [speakingText, setSpeakingText] = useState("");
  const inputRef = useRef(null);
  const endRef = useRef(null);
  const recognitionRef = useRef(null);

  const speechSupported = typeof window !== "undefined" && Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
  const speechOutputSupported = typeof window !== "undefined" && Boolean(window.speechSynthesis && window.SpeechSynthesisUtterance);

  useEffect(() => {
    let active = true;
    Promise.all([
      fetch("/profile").then((response) => response.ok ? response.json() : Promise.reject(new Error("Could not load the profile."))),
      fetch("/exercises").then((response) => response.ok ? response.json() : Promise.reject(new Error("Could not load the exercise library."))),
    ]).then(([savedProfile, exercises]) => {
      if (!active) return;
      setProfile(savedProfile);
      setLibrary(exercises);
      setActiveView(savedProfile ? "coach" : "profile");
    }).catch((loadError) => {
      if (active) setProfileError(loadError.message || "Could not load your saved profile.");
    }).finally(() => {
      if (active) setProfileLoaded(true);
    });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isLoading]);

  useEffect(() => () => {
    recognitionRef.current?.abort();
    window.speechSynthesis?.cancel();
  }, []);

  async function requestCoach(message, history) {
    setError("");
    setIsLoading(true);
    try {
      const response = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, history }),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(typeof payload.detail === "string" ? payload.detail : "The coach could not complete that request. Please try again.");
      }
      if (typeof payload.reply !== "string" || !payload.reply.trim()) {
        throw new Error("The coach returned an empty reply. Please try again.");
      }
      setMessages((current) => [...current, {
        role: "assistant",
        content: payload.reply.trim(),
        routine: payload.routine || null,
        exerciseIds: Array.isArray(payload.exercise_ids) ? payload.exercise_ids : [],
      }]);
      setFailedRequest(null);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "The coach could not be reached. Check that the app is running.");
      setFailedRequest({ message, history });
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  }

  async function sendMessage(event) {
    event.preventDefault();
    const message = draft.trim();
    if (!message || isLoading || !profile) return;
    const history = messages.map(({ role, content }) => ({ role, content }));
    setMessages((current) => [...current, { role: "user", content: message }]);
    setDraft("");
    setFailedRequest(null);
    await requestCoach(message, history);
  }

  async function retryFailedRequest() {
    if (!failedRequest || isLoading) return;
    await requestCoach(failedRequest.message, failedRequest.history);
  }

  async function saveProfile(profileData) {
    setProfileSaving(true);
    setProfileError("");
    try {
      const response = await fetch("/profile", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ profile: profileData, consent_to_gemini: true }),
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "The profile could not be saved.");
      setProfile(payload);
      setActiveView("coach");
    } catch (saveError) {
      setProfileError(saveError.message || "The profile could not be saved. Please try again.");
    } finally {
      setProfileSaving(false);
    }
  }

  async function removeProfile() {
    if (!window.confirm("Delete the profile saved on this computer?")) return;
    try {
      const response = await fetch("/profile", { method: "DELETE" });
      if (!response.ok) throw new Error("The profile could not be deleted.");
      setProfile(null);
      setMessages([]);
      setActiveView("profile");
      setProfileError("");
    } catch (deleteError) {
      setProfileError(deleteError.message || "The profile could not be deleted.");
    }
  }

  function startVoiceInput() {
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      setVoiceStatus("Speech input is not supported in this browser. You can type your question instead.");
      return;
    }
    const recognition = new Recognition();
    recognition.lang = navigator.language || "en-US";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onstart = () => setVoiceStatus("Listening…");
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript?.trim();
      if (transcript) setDraft((current) => `${current} ${transcript}`.trim());
      setVoiceStatus("");
    };
    recognition.onerror = (event) => {
      const errors = {
        "not-allowed": "Microphone access is blocked. Allow microphone access for this site in your browser settings, then try again.",
        "service-not-allowed": "This browser blocked its speech recognition service. Try the site in current Chrome or Edge and check internet access.",
        "audio-capture": "No working microphone was found. Connect or enable a microphone, then try again.",
        network: "The browser speech service could not connect. Check internet access and try again.",
        "no-speech": "No speech was heard. Check the microphone and try speaking a little louder.",
        aborted: "Microphone input was stopped. Press MIC and try again.",
      };
      const reason = event.error || "not reported by browser";
      setVoiceStatus(errors[event.error] || `Speech recognition stopped (${reason}). Check this site's microphone permission and internet connection, then try again.`);
    };
    recognition.onend = () => setVoiceStatus((current) => current === "Listening…" ? "" : current);
    recognitionRef.current = recognition;
    try {
      recognition.start();
    } catch {
      setVoiceStatus("Speech input could not start. Try again or type your question.");
    }
  }

  function readAloud(text) {
    if (!speechOutputSupported) return;
    if (speakingText === text) {
      window.speechSynthesis.cancel();
      setSpeakingText("");
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new window.SpeechSynthesisUtterance(text);
    utterance.onend = () => setSpeakingText("");
    utterance.onerror = () => setSpeakingText("");
    setSpeakingText(text);
    window.speechSynthesis.speak(utterance);
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  }

  function startNewChat() {
    setMessages([]);
    setDraft("");
    setError("");
    setFailedRequest(null);
    inputRef.current?.focus();
  }

  const goalLabel = GOALS.find(([value]) => value === profile?.goal)?.[1] || "Set your goal";
  const experienceLabel = EXPERIENCE.find(([value]) => value === profile?.experience)?.[1] || "";

  return (
    <div className="page-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="AI Gym Coach home">
          <span className="mark-wrap"><CoachMark /></span>
          <span className="brand-copy">
            <span className="brand-name">AI Gym Coach</span>
            <span className="brand-caption">PRACTICAL TRAINING GUIDANCE</span>
          </span>
        </a>
        <div className="session-badge"><span className="status-dot" />{profile ? "PROFILE SAVED LOCALLY" : "NO PROFILE SAVED"}</div>
      </header>

      <main className="main-content">
        <section className="intro" aria-labelledby="page-title">
          <p className="eyebrow">YOUR TRAINING DESK</p>
          <h1 id="page-title">A better question makes a better workout.</h1>
          <p className="intro-copy">A coach chat, your saved training basics, and a plan you can read at a glance.</p>
        </section>

        <nav className="view-tabs" aria-label="Coach sections">
          <button className={activeView === "coach" ? "view-tab active" : "view-tab"} type="button" onClick={() => setActiveView("coach")}>
            Coach
          </button>
          <button className={activeView === "profile" ? "view-tab active" : "view-tab"} type="button" onClick={() => setActiveView("profile")}>
            Training profile
          </button>
        </nav>

        {!profileLoaded ? (
          <section className="profile-panel" aria-live="polite"><p>Loading your local profile…</p></section>
        ) : activeView === "profile" ? (
          <ProfileForm profile={profile} onSave={saveProfile} onDelete={removeProfile} isSaving={profileSaving} error={profileError} />
        ) : !profile ? (
          <section className="profile-panel profile-required">
            <p className="eyebrow">FIRST STEP</p>
            <h2>Set up your training profile.</h2>
            <p>Your details help the coach keep suggestions relevant. The profile stays on this computer.</p>
            <button className="send-button" type="button" onClick={() => setActiveView("profile")}><span>ADD PROFILE</span><span aria-hidden="true">→</span></button>
          </section>
        ) : (
          <>
            <div className="profile-summary">
              <div><span className="summary-label">CURRENT FOCUS</span><strong>{goalLabel}</strong><span>{experienceLabel} · {profile.equipment.join(", ")}</span></div>
              <button className="text-button" type="button" onClick={() => setActiveView("profile")}>Edit profile</button>
            </div>

            <section className="chat-panel" aria-label="Coach conversation">
              <div className="chat-heading">
                <div><span className="chat-heading-label">CONVERSATION</span><span className="chat-heading-subtitle">Profile details are sent with each request</span></div>
                <div className="chat-heading-tools">
                  <span className="no-save-label">CHAT NOT SAVED</span>
                  {messages.length > 0 && <button className="text-button" type="button" onClick={startNewChat}>New chat</button>}
                </div>
              </div>

              <div className={"conversation " + (messages.length === 0 ? "conversation-empty" : "")} aria-live="polite" aria-relevant="additions text">
                {messages.length === 0 ? (
                  <div className="empty-state">
                    <span className="empty-rule" />
                    <h2>What are you working on?</h2>
                    <p>Ask for a routine or help with an exercise. The coach can use your saved profile to fill in the basics.</p>
                    <div className="starter-prompts" aria-label="Try a starter question">
                      {["Build me a weekly routine.", "How do I do a squat?", "Help me warm up for training."].map((prompt) => (
                        <button className="prompt-chip" key={prompt} type="button" onClick={() => { setDraft(prompt); inputRef.current?.focus(); }}>{prompt}</button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="message-list">
                    {messages.map((message, index) => (
                      <ChatMessage key={message.role + "-" + index} message={message} library={library} onSpeak={readAloud} speaking={speakingText === message.content} canSpeak={speechOutputSupported} />
                    ))}
                    {isLoading && <div className="message-row message-row-coach" role="status"><div className="message-ident">COACH</div><div className="message-bubble coach-bubble loading-copy">Thinking through your question<span className="loading-mark" aria-hidden="true">…</span></div></div>}
                    <div ref={endRef} />
                  </div>
                )}
              </div>

              {error && <div className="error-notice" role="alert"><span className="error-label">COACH UNAVAILABLE</span><span>{error}</span>{failedRequest && <button className="retry-button" type="button" onClick={retryFailedRequest} disabled={isLoading}>Try again</button>}</div>}

              <form className="composer" onSubmit={sendMessage}>
                <label htmlFor="message-input">YOUR MESSAGE</label>
                <div className="composer-row">
                  <textarea id="message-input" ref={inputRef} value={draft} onChange={(event) => setDraft(event.target.value)} onKeyDown={handleKeyDown} maxLength={2000} placeholder="Ask about a routine or an exercise…" rows={2} disabled={isLoading} />
                  <div className="composer-actions">
                    {speechSupported && <button className="mic-button" type="button" onClick={startVoiceInput} disabled={isLoading} aria-label="Speak your question" title="Speak your question">MIC</button>}
                    <button className="send-button" type="submit" disabled={!draft.trim() || isLoading}><span>{isLoading ? "SENDING" : "SEND"}</span><span aria-hidden="true" className="send-arrow">→</span></button>
                  </div>
                </div>
                <div className="composer-foot"><span>ENTER TO SEND · SHIFT + ENTER FOR A NEW LINE</span><span>{draft.length}/2000</span></div>
                {voiceStatus && <p className="voice-status" role="status">{voiceStatus}</p>}
                {speechSupported && <p className="voice-hint">Speech recognition may send audio to a browser-provided service.</p>}
                {!speechSupported && <p className="voice-hint">Voice input is not available in this browser. Typing still works.</p>}
              </form>
            </section>

            <footer className="safety-note"><span className="safety-rule" /><p>General fitness information only. Stop if movement causes pain and speak with a doctor or physiotherapist.</p></footer>
          </>
        )}
      </main>
    </div>
  );
}
