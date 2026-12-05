import React, { useState } from 'react';
import axios from 'axios';

const API = 'http://127.0.0.1:8000';

// Auth: every request carries the login token (set in handleLogin).
// A 401 during a logged-in session means the token expired, so go back to the login screen.
let onUnauthorized = () => {};
axios.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && axios.defaults.headers.common['Authorization']) {
      onUnauthorized();
    }
    return Promise.reject(error);
  }
);

const colors = {
  bg: '#080C14',
  surface: '#0F1623',
  surface2: '#161E2E',
  border: 'rgba(255,255,255,0.07)',
  saffron: '#FF9933',
  saffronDim: 'rgba(255,153,51,0.12)',
  green: '#22C55E',
  white: '#F0F4FF',
  muted: '#6B7A99',
  danger: '#EF4444',
};

const s = {
  app: { minHeight: '100vh', background: colors.bg, color: colors.white, fontFamily: "'DM Sans', sans-serif" },
  nav: { position: 'fixed', top: 0, left: 0, right: 0, height: 60, background: 'rgba(8,12,20,0.95)', borderBottom: `1px solid ${colors.border}`, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 24px', zIndex: 100, backdropFilter: 'blur(20px)' },
  logo: { fontSize: 22, color: colors.saffron, fontWeight: 700, letterSpacing: -0.5 },
  navTabs: { display: 'flex', gap: 4, background: colors.surface, padding: 4, borderRadius: 10, border: `1px solid ${colors.border}` },
  screen: { padding: '80px 24px 24px', maxWidth: 480, margin: '0 auto' },
  card: { background: colors.surface, border: `1px solid ${colors.border}`, borderRadius: 14, padding: 18, marginBottom: 12 },
  btnPrimary: { width: '100%', padding: 16, background: colors.saffron, color: '#000', border: 'none', borderRadius: 14, fontSize: 15, fontWeight: 600, cursor: 'pointer', fontFamily: "'DM Sans', sans-serif", marginTop: 12 },
  statValue: { fontSize: 28, fontWeight: 600, color: colors.saffron, fontFamily: "'DM Mono', monospace", lineHeight: 1, marginBottom: 4 },
  statLabel: { fontSize: 12, color: colors.muted },
  sectionLabel: { fontSize: 11, fontWeight: 600, letterSpacing: 1.5, textTransform: 'uppercase', color: colors.muted, marginBottom: 12 },
  input: { width: '100%', padding: '12px 16px', background: colors.surface2, border: `1px solid ${colors.border}`, borderRadius: 12, fontSize: 15, color: colors.white, fontFamily: "'DM Sans', sans-serif", outline: 'none', boxSizing: 'border-box', marginBottom: 12 },
};

function NavTab({ label, active, onClick }) {
  return (
    <button onClick={onClick} style={{ padding: '6px 16px', borderRadius: 7, fontSize: 13, fontWeight: 500, cursor: 'pointer', border: 'none', background: active ? colors.saffron : 'transparent', color: active ? '#000' : colors.muted, fontFamily: "'DM Sans', sans-serif", transition: 'all 0.2s' }}>
      {label}
    </button>
  );
}

// ─── AUTH SCREEN ───
function AuthScreen({ onLogin }) {
  const [isRegister, setIsRegister] = useState(false);
  const [form, setForm] = useState({ name: '', email: '', password: '', username: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setError('');
    setLoading(true);
    try {
      if (isRegister) {
        if (!form.name || !form.email || !form.password || !form.username) {
          setError('All fields required'); setLoading(false); return;
        }
        await axios.post(`${API}/auth/register`, form);
        const res = await axios.post(`${API}/auth/login`, { email: form.email, password: form.password });
        onLogin(res.data.student_id, res.data.name, res.data.username, res.data.access_token);
      } else {
        if (!form.email || !form.password) {
          setError('Email and password required'); setLoading(false); return;
        }
        const res = await axios.post(`${API}/auth/login`, {
          email: form.email,
          password: form.password
        });
        onLogin(res.data.student_id, res.data.name, res.data.username, res.data.access_token);
      }
    } catch (e) {
      setError(e.response?.data?.detail || 'Something went wrong');
    }
    setLoading(false);
  };

  return (
    <div style={{ minHeight: '100vh', background: colors.bg, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 24 }}>
      <div style={{ width: '100%', maxWidth: 380 }}>
        <div style={{ textAlign: 'center', marginBottom: 40 }}>
          <div style={{ fontSize: 52, color: colors.saffron, fontWeight: 700, marginBottom: 8 }}>भाषामाँ</div>
          <div style={{ fontSize: 14, color: colors.muted }}>Adaptive Indic Language Learning</div>
        </div>

        <div style={{ background: colors.surface, border: `1px solid ${colors.border}`, borderRadius: 20, padding: 28 }}>
          <div style={{ fontSize: 20, fontWeight: 600, marginBottom: 24, color: colors.white }}>
            {isRegister ? 'Create Account' : 'Welcome Back'}
          </div>

          {isRegister && (
            <>
              <div style={{ fontSize: 12, color: colors.muted, marginBottom: 6 }}>Full Name</div>
              <input
                style={s.input}
                placeholder="Milind Bansal"
                value={form.name}
                onChange={e => setForm({ ...form, name: e.target.value })}
              />
              <div style={{ fontSize: 12, color: colors.muted, marginBottom: 6 }}>Username</div>
              <input
                style={s.input}
                placeholder="milind"
                value={form.username}
                onChange={e => setForm({ ...form, username: e.target.value })}
              />
            </>
          )}

          <div style={{ fontSize: 12, color: colors.muted, marginBottom: 6 }}>Email</div>
          <input
            style={s.input}
            placeholder="milind@gmail.com"
            type="email"
            value={form.email}
            onChange={e => setForm({ ...form, email: e.target.value })}
          />

          <div style={{ fontSize: 12, color: colors.muted, marginBottom: 6 }}>Password</div>
          <input
            style={s.input}
            placeholder="••••••"
            type="password"
            value={form.password}
            onChange={e => setForm({ ...form, password: e.target.value })}
          />

          {error && (
            <div style={{ color: colors.danger, fontSize: 13, marginBottom: 12, padding: '8px 12px', background: 'rgba(239,68,68,0.08)', borderRadius: 8, border: '1px solid rgba(239,68,68,0.2)' }}>
              {error}
            </div>
          )}

          <button onClick={handleSubmit} style={{ ...s.btnPrimary, marginTop: 8, opacity: loading ? 0.7 : 1 }} disabled={loading}>
            {loading ? 'Please wait...' : isRegister ? 'Create Account' : 'Login'}
          </button>

          <div style={{ textAlign: 'center', marginTop: 20, fontSize: 13, color: colors.muted }}>
            {isRegister ? 'Already have an account? ' : 'New to BhashaMaa? '}
            <span
              onClick={() => { setIsRegister(!isRegister); setError(''); }}
              style={{ color: colors.saffron, cursor: 'pointer', fontWeight: 600 }}
            >
              {isRegister ? 'Login' : 'Register'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

function HomeScreen({ onNavigate, studentId, userName }) {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadStats = async () => {
    setLoading(true);
    try {
      const res = await axios.get(`${API}/student/${studentId}/stats`);
      setStats(res.data);
    } catch (e) {}
    setLoading(false);
  };

  React.useEffect(() => { loadStats(); }, []);

  return (
    <div style={s.screen}>
      <div style={{ marginTop: 16, marginBottom: 28 }}>
        <div style={{ fontSize: 48, color: colors.saffron, lineHeight: 1, marginBottom: 4, fontWeight: 700 }}>नमस्ते</div>
        <div style={{ fontSize: 14, color: colors.muted }}>Welcome back, <span style={{ color: colors.white, fontWeight: 500 }}>{userName}</span></div>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 20 }}>
        {[
          { value: stats ? stats.total_words : '—', label: 'Words tracked' },
          { value: stats ? `${stats.words?.filter(w => w.p_know >= 0.85).length || 0}` : '—', label: 'Mastered' },
          { value: stats ? `${stats.words?.filter(w => w.p_know < 0.50).length || 0}` : '—', label: 'Need review' },
          { value: '🔥 Streak', label: 'Keep going!' },
        ].map((stat, i) => (
          <div key={i} style={s.card}>
            <div style={s.statValue}>{loading ? '...' : stat.value}</div>
            <div style={s.statLabel}>{stat.label}</div>
          </div>
        ))}
      </div>
      <div style={{ marginBottom: 20 }}>
        <div style={s.sectionLabel}>Currently Learning</div>
        <div style={{ display: 'flex', gap: 10 }}>
          {['Hindi', 'Tamil', 'Telugu'].map((lang, i) => (
            <div key={i} style={{ padding: '10px 18px', borderRadius: 12, border: `1px solid ${i === 0 ? colors.saffron : colors.border}`, background: i === 0 ? colors.saffronDim : colors.surface, color: i === 0 ? colors.saffron : colors.muted, fontSize: 14, fontWeight: 500, cursor: 'pointer' }}>
              {lang}
            </div>
          ))}
        </div>
      </div>
      {stats && stats.words && stats.words.length > 0 && (
        <div style={{ marginBottom: 20 }}>
          <div style={s.sectionLabel}>Due For Review</div>
          {stats.words.slice(0, 3).map((word, i) => (
            <div key={i} style={{ ...s.card, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '12px 16px' }}>
              <div>
                <div style={{ fontSize: 20, color: colors.saffron }}>{word.hindi}</div>
                <div style={{ fontSize: 13, color: colors.muted }}>{word.english}</div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div style={{ width: 60, height: 4, background: colors.surface2, borderRadius: 2, overflow: 'hidden', marginBottom: 4 }}>
                  <div style={{ width: `${word.p_know * 100}%`, height: '100%', background: word.p_know < 0.5 ? colors.danger : colors.saffron, borderRadius: 2 }} />
                </div>
                <div style={{ fontSize: 11, color: colors.muted, fontFamily: "'DM Mono', monospace" }}>{Math.round(word.p_know * 100)}%</div>
              </div>
            </div>
          ))}
        </div>
      )}
      <button style={s.btnPrimary} onClick={() => onNavigate('flashcard')}>▶ Start Learning</button>
    </div>
  );
}

function FlashcardScreen({ onNavigate, studentId }) {
  const [session, setSession] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [loading, setLoading] = useState(true);
  const [bktUpdate, setBktUpdate] = useState(null);

  React.useEffect(() => { loadSession(); }, []);

  const loadSession = async () => {
    setLoading(true);
    try {
      const res = await axios.post(`${API}/session/start`, { student_id: studentId, language: 'Hindi', session_size: 10 });
      if (res.data.words && res.data.words.length > 0) setSession(res.data.words);
    } catch (e) {}
    setLoading(false);
  };

  const handleAnswer = async (correct) => {
    const word = session[currentIndex];
    try {
      const res = await axios.post(`${API}/answer`, { student_id: studentId, word_id: word.word_id, correct });
      setBktUpdate(res.data);
    } catch (e) {}
    setTimeout(() => {
      setBktUpdate(null);
      setFlipped(false);
      if (currentIndex < session.length - 1) setCurrentIndex(currentIndex + 1);
      else onNavigate('home');
    }, 1500);
  };

  if (loading) return <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}><div style={{ color: colors.muted }}>Loading your session...</div></div>;
  if (session.length === 0) return <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}><div style={{ fontSize: 32, marginBottom: 12 }}>🎉</div><div style={{ color: colors.white, fontSize: 18, fontWeight: 600 }}>Nothing due!</div></div>;

  const word = session[currentIndex];

  return (
    <div style={s.screen}>
      <div style={{ ...s.card, display: 'flex', alignItems: 'center', gap: 12, marginTop: 16 }}>
        <div style={{ fontSize: 11, color: colors.muted, textTransform: 'uppercase', letterSpacing: 1, whiteSpace: 'nowrap' }}>BKT Mastery</div>
        <div style={{ flex: 1, height: 6, background: colors.surface2, borderRadius: 3, overflow: 'hidden' }}>
          <div style={{ width: `${(bktUpdate ? bktUpdate.p_know_after : word.p_know) * 100}%`, height: '100%', background: `linear-gradient(90deg, ${colors.danger}, ${colors.saffron}, ${colors.green})`, borderRadius: 3, transition: 'width 0.6s ease' }} />
        </div>
        <div style={{ fontSize: 13, color: colors.saffron, fontFamily: "'DM Mono', monospace", minWidth: 40, textAlign: 'right' }}>
          {Math.round((bktUpdate ? bktUpdate.p_know_after : word.p_know) * 100)}%
        </div>
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <div style={{ fontSize: 13, color: colors.muted, fontFamily: "'DM Mono', monospace" }}>Card {currentIndex + 1} of {session.length}</div>
        <div style={{ fontSize: 11, fontWeight: 600, letterSpacing: 1, textTransform: 'uppercase', color: colors.saffron, background: colors.saffronDim, padding: '4px 10px', borderRadius: 20, border: `1px solid rgba(255,153,51,0.2)` }}>
          {word.is_new ? 'New Word' : 'Review'}
        </div>
      </div>
      <div onClick={() => setFlipped(!flipped)} style={{ background: flipped ? colors.surface2 : colors.surface, border: `1px solid ${colors.border}`, borderRadius: 20, height: 240, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', cursor: 'pointer', marginBottom: 16, transition: 'background 0.3s', padding: 32 }}>
        {!flipped ? (
          <>
            <div style={{ fontSize: 56, color: colors.saffron, marginBottom: 12, textAlign: 'center' }}>{word.hindi}</div>
            <div style={{ fontSize: 12, color: colors.muted, opacity: 0.6 }}>tap to reveal →</div>
          </>
        ) : (
          <>
            <div style={{ fontSize: 24, fontWeight: 500, color: colors.white, marginBottom: 8 }}>{word.english}</div>
            {word.transliteration && <div style={{ fontSize: 14, color: colors.muted, fontFamily: "'DM Mono', monospace" }}>{word.transliteration}</div>}
          </>
        )}
      </div>
      {bktUpdate && (
        <div style={{ padding: '12px 16px', borderRadius: 12, marginBottom: 12, textAlign: 'center', background: bktUpdate.correct ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.08)', border: `1px solid ${bktUpdate.correct ? 'rgba(34,197,94,0.2)' : 'rgba(239,68,68,0.2)'}`, color: bktUpdate.correct ? colors.green : colors.danger, fontSize: 14, fontWeight: 500 }}>
          {bktUpdate.message} p_know: {Math.round(bktUpdate.p_know_before * 100)}% → {Math.round(bktUpdate.p_know_after * 100)}%
        </div>
      )}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
        <button onClick={() => handleAnswer(true)} style={{ padding: 14, background: 'rgba(34,197,94,0.12)', color: colors.green, border: `1px solid rgba(34,197,94,0.3)`, borderRadius: 12, fontSize: 14, fontWeight: 600, cursor: 'pointer', fontFamily: "'DM Sans', sans-serif" }}>✓ Know it</button>
        <button onClick={() => handleAnswer(false)} style={{ padding: 14, background: 'rgba(239,68,68,0.1)', color: colors.danger, border: `1px solid rgba(239,68,68,0.25)`, borderRadius: 12, fontSize: 14, fontWeight: 600, cursor: 'pointer', fontFamily: "'DM Sans', sans-serif" }}>↺ Still learning</button>
      </div>
    </div>
  );
}

function ProgressScreen({ studentId }) {
  const [words, setWords] = useState([]);
  const [loading, setLoading] = useState(true);

  React.useEffect(() => {
    axios.get(`${API}/student/${studentId}/stats`)
      .then(res => { setWords(res.data.words || []); setLoading(false); })
      .catch(() => { setWords([]); setLoading(false); });
  }, []);

  return (
    <div style={s.screen}>
      <div style={{ marginTop: 16, marginBottom: 24 }}>
        <div style={{ fontSize: 22, fontWeight: 600, marginBottom: 4 }}>Your Progress</div>
        <div style={{ fontSize: 13, color: colors.muted }}>Word mastery — forgetting curves</div>
      </div>
      {loading ? (
        <div style={{ color: colors.muted, textAlign: 'center' }}>Loading...</div>
      ) : words.map((word, i) => {
        const pct = Math.round((word.p_know || 0) * 100);
        const color = pct >= 85 ? colors.green : pct >= 50 ? colors.saffron : colors.danger;
        return (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '12px 0', borderBottom: `1px solid ${colors.border}` }}>
            <div style={{ fontSize: 22, color: colors.white, minWidth: 60 }}>{word.hindi || '—'}</div>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: 13, color: colors.muted, marginBottom: 6 }}>{word.english}</div>
              <div style={{ height: 5, background: colors.surface2, borderRadius: 3, overflow: 'hidden' }}>
                <div style={{ width: `${pct}%`, height: '100%', background: color, borderRadius: 3, transition: 'width 1s ease' }} />
              </div>
            </div>
            <div style={{ fontSize: 13, color, fontFamily: "'DM Mono', monospace", minWidth: 40, textAlign: 'right' }}>{pct}%</div>
            <div style={{ fontSize: 16 }}>{pct >= 85 ? '✅' : pct >= 50 ? '⚠️' : '🔴'}</div>
          </div>
        );
      })}
    </div>
  );
}

function QuizScreen({ studentId }) {
  const [question, setQuestion] = useState(null);
  const [selected, setSelected] = useState(null);
  const [answered, setAnswered] = useState(false);
  const [loading, setLoading] = useState(true);
  const [score, setScore] = useState({ correct: 0, total: 0 });
  const [bktUpdate, setBktUpdate] = useState(null);
  const [mode, setMode] = useState('hindi_to_english');

  React.useEffect(() => { loadQuestion(); }, [mode]);

  const loadQuestion = async () => {
    setLoading(true);
    setSelected(null);
    setAnswered(false);
    setBktUpdate(null);
    try {
      const res = await axios.get(`${API}/quiz/${studentId}?language=Hindi&mode=${mode}`);
      setQuestion(res.data.error ? null : res.data);
    } catch (e) {}
    setLoading(false);
  };

  const handleAnswer = async (option) => {
    if (answered) return;
    setSelected(option);
    setAnswered(true);
    const correct = option === question.correct;
    setScore(prev => ({ correct: prev.correct + (correct ? 1 : 0), total: prev.total + 1 }));
    try {
      const res = await axios.post(`${API}/answer`, { student_id: studentId, word_id: question.word_id, correct });
      setBktUpdate(res.data);
    } catch (e) {}
  };

  if (loading) return <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}><div style={{ color: colors.muted }}>Loading question...</div></div>;
  if (!question) return <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}><div style={{ fontSize: 32, marginBottom: 12 }}>🎉</div><div style={{ color: colors.white, fontSize: 18, fontWeight: 600 }}>All caught up!</div></div>;

  return (
    <div style={s.screen}>
      <div style={{ ...s.card, display: 'flex', alignItems: 'center', gap: 12, marginTop: 16 }}>
        <div style={{ fontSize: 11, color: colors.muted, textTransform: 'uppercase', letterSpacing: 1, whiteSpace: 'nowrap' }}>BKT</div>
        <div style={{ flex: 1, height: 6, background: colors.surface2, borderRadius: 3, overflow: 'hidden' }}>
          <div style={{ width: `${(bktUpdate ? bktUpdate.p_know_after : question.p_know) * 100}%`, height: '100%', background: `linear-gradient(90deg, ${colors.danger}, ${colors.saffron}, ${colors.green})`, borderRadius: 3, transition: 'width 0.6s ease' }} />
        </div>
        <div style={{ fontSize: 13, color: colors.saffron, fontFamily: "'DM Mono', monospace", minWidth: 40, textAlign: 'right' }}>
          {Math.round((bktUpdate ? bktUpdate.p_know_after : question.p_know) * 100)}%
        </div>
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <div style={{ display: 'flex', gap: 8 }}>
          <button onClick={() => setMode('hindi_to_english')} style={{ padding: '5px 12px', borderRadius: 20, fontSize: 12, fontWeight: 600, cursor: 'pointer', border: 'none', background: mode === 'hindi_to_english' ? colors.saffron : colors.surface2, color: mode === 'hindi_to_english' ? '#000' : colors.muted, fontFamily: "'DM Sans', sans-serif" }}>
            Hindi → English
          </button>
          <button onClick={() => setMode('english_to_hindi')} style={{ padding: '5px 12px', borderRadius: 20, fontSize: 12, fontWeight: 600, cursor: 'pointer', border: 'none', background: mode === 'english_to_hindi' ? colors.saffron : colors.surface2, color: mode === 'english_to_hindi' ? '#000' : colors.muted, fontFamily: "'DM Sans', sans-serif" }}>
            English → Hindi
          </button>
        </div>
        <div style={{ fontSize: 13, color: colors.saffron, fontFamily: "'DM Mono', monospace", background: colors.saffronDim, padding: '4px 12px', borderRadius: 20, border: '1px solid rgba(255,153,51,0.2)' }}>
          {score.correct}/{score.total} correct
        </div>
      </div>
      <div style={{ textAlign: 'center', marginBottom: 12 }}>
        <span style={{ fontSize: 11, fontWeight: 600, letterSpacing: 1.5, textTransform: 'uppercase', color: colors.saffron, background: colors.saffronDim, padding: '4px 12px', borderRadius: 20, border: '1px solid rgba(255,153,51,0.2)' }}>
          {question.category}
        </span>
      </div>
      <div style={{ ...s.card, textAlign: 'center', padding: 32, marginBottom: 16 }}>
        <div style={{ fontSize: 13, color: colors.muted, marginBottom: 12, letterSpacing: 1, textTransform: 'uppercase' }}>What does this mean?</div>
        <div style={{ fontSize: 56, color: colors.saffron, lineHeight: 1.2 }}>{question.hindi}</div>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 16 }}>
        {question.options.map((option, i) => {
          const isCorrect = option === question.correct;
          const isSelected = selected === option;
          let bg = colors.surface, border = colors.border, color = colors.white;
          if (answered) {
            if (isCorrect) { bg = 'rgba(34,197,94,0.12)'; border = 'rgba(34,197,94,0.3)'; color = colors.green; }
            else if (isSelected) { bg = 'rgba(239,68,68,0.1)'; border = 'rgba(239,68,68,0.25)'; color = colors.danger; }
          }
          return (
            <button key={i} onClick={() => handleAnswer(option)} style={{ padding: 18, background: bg, border: `1px solid ${border}`, borderRadius: 12, fontSize: 14, fontWeight: 500, cursor: answered ? 'default' : 'pointer', color, fontFamily: "'DM Sans', sans-serif", transition: 'all 0.2s', minHeight: 60 }}>
              {option}
            </button>
          );
        })}
      </div>
      {answered && (
        <>
          <div style={{ padding: '12px 16px', borderRadius: 12, marginBottom: 12, textAlign: 'center', background: selected === question.correct ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.08)', border: `1px solid ${selected === question.correct ? 'rgba(34,197,94,0.2)' : 'rgba(239,68,68,0.2)'}`, color: selected === question.correct ? colors.green : colors.danger, fontSize: 14, fontWeight: 500 }}>
            {selected === question.correct
              ? `✅ Correct! p_know: ${Math.round(question.p_know * 100)}% → ${bktUpdate ? Math.round(bktUpdate.p_know_after * 100) : '...'}%`
              : `❌ Wrong. Answer: ${question.correct}. p_know: ${Math.round(question.p_know * 100)}% → ${bktUpdate ? Math.round(bktUpdate.p_know_after * 100) : '...'}%`
            }
          </div>
          <button onClick={loadQuestion} style={s.btnPrimary}>Next Question →</button>
        </>
      )}
    </div>
  );
}

// ─── TYPE SCREEN ───
function TypeScreen({ studentId }) {
  const [word, setWord] = useState(null);
  const [loading, setLoading] = useState(true);
  const [launching, setLaunching] = useState(false);
  const [result, setResult] = useState(null);

  React.useEffect(() => { loadWord(); }, []);

  const loadWord = async () => {
    setLoading(true);
    setResult(null);
    try {
      const res = await axios.get(`${API}/quiz/${studentId}?language=Hindi&mode=hindi_to_english`);
      if (!res.data.error) {
        setWord({
          word_id: res.data.word_id,
          hindi: res.data.hindi,
          english: res.data.correct,
          category: res.data.category,
          p_know: res.data.p_know
        });
      }
    } catch (e) {}
    setLoading(false);
  };

  const launchKeyboard = async () => {
    if (!word) return;
    setLaunching(true);
    setResult(null);
    try {
      const res = await axios.post(
        `${API}/cv_keyboard/start?student_id=${studentId}&word_id=${word.word_id}`
      );
      setResult(res.data);
    } catch (e) {
      setResult({ error: 'CV keyboard failed to launch. Make sure camera is connected.' });
    }
    setLaunching(false);
  };

  if (loading) return (
    <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}>
      <div style={{ color: colors.muted }}>Loading word...</div>
    </div>
  );

  if (!word) return (
    <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}>
      <div style={{ fontSize: 32, marginBottom: 12 }}>🎉</div>
      <div style={{ color: colors.white, fontSize: 18, fontWeight: 600 }}>All caught up!</div>
    </div>
  );

  return (
    <div style={s.screen}>
      <div style={{ marginTop: 16, marginBottom: 16 }}>
        <div style={{ fontSize: 22, fontWeight: 600, marginBottom: 4 }}>Type in Hindi</div>
        <div style={{ fontSize: 13, color: colors.muted }}>Vision-based Devanagari keyboard</div>
      </div>

      {/* BKT Bar */}
      <div style={{ ...s.card, display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{ fontSize: 11, color: colors.muted, textTransform: 'uppercase', letterSpacing: 1, whiteSpace: 'nowrap' }}>BKT</div>
        <div style={{ flex: 1, height: 6, background: colors.surface2, borderRadius: 3, overflow: 'hidden' }}>
          <div style={{ width: `${word.p_know * 100}%`, height: '100%', background: `linear-gradient(90deg, ${colors.danger}, ${colors.saffron}, ${colors.green})`, borderRadius: 3 }} />
        </div>
        <div style={{ fontSize: 13, color: colors.saffron, fontFamily: "'DM Mono', monospace", minWidth: 40, textAlign: 'right' }}>
          {Math.round(word.p_know * 100)}%
        </div>
      </div>

      {/* Word card */}
      <div style={{ ...s.card, textAlign: 'center', padding: 32 }}>
        <div style={{ fontSize: 13, color: colors.muted, marginBottom: 12, letterSpacing: 1, textTransform: 'uppercase' }}>
          Type this word in Hindi
        </div>
        <div style={{ fontSize: 32, color: colors.white, fontWeight: 600, marginBottom: 8 }}>
          {word.english}
        </div>
        <div style={{ fontSize: 48, color: colors.saffron }}>
          {result && !result.error ? word.hindi : '\u2022 \u2022 \u2022'}
        </div>
        <div style={{ fontSize: 13, color: colors.muted, marginTop: 8 }}>
          {word.category}
        </div>
      </div>

      {/* Instructions */}
      <div style={{ ...s.card, padding: 16 }}>
        <div style={{ fontSize: 12, color: colors.muted, lineHeight: 1.8 }}>
          1. Click Launch below — CV keyboard opens<br/>
          2. Point index finger at Devanagari keys<br/>
          3. Hold 1.5s on each key to select<br/>
          4. Press Enter or hover ENTER when done
        </div>
      </div>

      {/* Result */}
      {result && (
        <div style={{
          ...s.card,
          textAlign: 'center',
          padding: 20,
          background: result.correct ? 'rgba(34,197,94,0.1)' : 'rgba(239,68,68,0.08)',
          border: `1px solid ${result.correct ? 'rgba(34,197,94,0.3)' : 'rgba(239,68,68,0.25)'}`,
        }}>
          <div style={{ fontSize: 18, fontWeight: 600, color: result.correct ? colors.green : colors.danger, marginBottom: 8 }}>
            {result.correct ? '✅ Correct!' : '❌ Not quite'}
          </div>
          <div style={{ fontSize: 14, color: colors.muted }}>
            {result.message}
          </div>
        </div>
      )}

      {/* Buttons */}
      <button
        onClick={launchKeyboard}
        disabled={launching}
        style={{ ...s.btnPrimary, opacity: launching ? 0.7 : 1 }}
      >
        {launching ? '⏳ CV Keyboard Running...' : '🖐 Launch CV Keyboard'}
      </button>

      {result && (
        <button onClick={loadWord} style={{
          ...s.btnPrimary,
          background: colors.surface2,
          color: colors.white,
          border: `1px solid ${colors.border}`,
          marginTop: 8
        }}>
          Next Word →
        </button>
      )}
    </div>
  );
}

export default function App() {
  const [screen, setScreen] = useState('home');
  const [studentId, setStudentId] = useState(null);
  const [userName, setUserName] = useState('');
  const [username, setUsername] = useState('');

  const handleLogin = (id, name, uname, token) => {
    axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    setStudentId(id);
    setUserName(name);
    setUsername(uname);
    setScreen('home');
  };

  const handleLogout = () => {
    delete axios.defaults.headers.common['Authorization'];
    setStudentId(null);
    setUserName('');
    setUsername('');
    setScreen('home');
  };

  onUnauthorized = handleLogout;
  if (!studentId) return <AuthScreen onLogin={handleLogin} />;

  const tabs = [
    { id: 'home', label: 'Home' },
    { id: 'flashcard', label: 'Cards' },
    { id: 'quiz', label: 'Quiz' },
    { id: 'speak', label: 'Speak' },
    { id: 'progress', label: 'Progress' },
          { id: 'type', label: 'Type' },
  ];

  return (
    <div style={s.app}>
      <nav style={s.nav}>
        <div style={s.logo}>भाषामाँ</div>
        <div style={s.navTabs}>
          {tabs.map(tab => <NavTab key={tab.id} label={tab.label} active={screen === tab.id} onClick={() => setScreen(tab.id)} />)}
        </div>
        <button onClick={handleLogout} style={{ background: 'transparent', border: `1px solid ${colors.border}`, color: colors.muted, padding: '5px 12px', borderRadius: 20, fontSize: 12, cursor: 'pointer', fontFamily: "'DM Sans', sans-serif" }}>
          Logout
        </button>
      </nav>
      {screen === 'home' && <HomeScreen onNavigate={setScreen} studentId={studentId} userName={userName} />}
      {screen === 'flashcard' && <FlashcardScreen onNavigate={setScreen} studentId={studentId} />}
      {screen === 'quiz' && <QuizScreen studentId={studentId} />}
      {screen === 'speak' && <SpeakScreen studentId={studentId} />}
      {screen === 'type' && <TypeScreen studentId={studentId} />}
      {screen === 'progress' && <ProgressScreen studentId={studentId} />}
    </div>
  );
}

// ─── SPEAK SCREEN ───
function SpeakScreen({ studentId }) {
  const [word, setWord] = useState(null);
  const [loading, setLoading] = useState(true);
  const [recording, setRecording] = useState(false);
  const [score, setScore] = useState(null);
  const [scoring, setScoring] = useState(false);
  const [mediaRecorder, setMediaRecorder] = useState(null);
  const [mode, setMode] = useState('read_speak');

  React.useEffect(() => { loadWord(); }, []);

  const loadWord = async () => {
    setLoading(true);
    setScore(null);
    try {
      const res = await axios.get(`${API}/quiz/${studentId}?language=Hindi&mode=hindi_to_english`);
      if (!res.data.error) {
        setWord({
          word_id: res.data.word_id,
          hindi: res.data.hindi,
          english: res.data.correct,
          category: res.data.category,
          p_know: res.data.p_know
        });
      }
    } catch (e) {}
    setLoading(false);
  };

  const playAudio = async () => {
    try {
      const res = await axios.get(
        `${API}/pronunciation/play?word=${encodeURIComponent(word.hindi)}&language=Hindi`,
        { responseType: 'blob' }
      );
      const url = URL.createObjectURL(res.data);
      const audio = new Audio(url);
      audio.play();
    } catch (e) {
      console.log('Audio play failed', e);
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      const chunks = [];

      recorder.ondataavailable = e => chunks.push(e.data);
      recorder.onstop = async () => {
        const blob = new Blob(chunks, { type: 'audio/wav' });
        await submitAudio(blob);
        stream.getTracks().forEach(t => t.stop());
      };

      recorder.start();
      setMediaRecorder(recorder);
      setRecording(true);

      // Auto stop after 4 seconds
      setTimeout(() => {
        if (recorder.state === 'recording') {
          recorder.stop();
          setRecording(false);
        }
      }, 4000);
    } catch (e) {
      alert('Microphone access needed. Please allow mic access.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorder && mediaRecorder.state === 'recording') {
      mediaRecorder.stop();
      setRecording(false);
    }
  };

  const submitAudio = async (blob) => {
    setScoring(true);
    try {
      const formData = new FormData();
      formData.append('audio', blob, 'recording.wav');
      formData.append('word', word.hindi);
      formData.append('language', 'Hindi');

      const res = await axios.post(`${API}/pronunciation/score`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setScore(res.data);

      // Update BKT based on score
      const correct = res.data.score >= 70;
      await axios.post(`${API}/answer`, {
        student_id: studentId,
        word_id: word.word_id,
        correct
      });
    } catch (e) {
      console.log('Scoring failed', e);
    }
    setScoring(false);
  };

  if (loading) return (
    <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}>
      <div style={{ color: colors.muted }}>Loading word...</div>
    </div>
  );

  if (!word) return (
    <div style={{ ...s.screen, textAlign: 'center', paddingTop: 120 }}>
      <div style={{ fontSize: 32, marginBottom: 12 }}>🎉</div>
      <div style={{ color: colors.white, fontSize: 18, fontWeight: 600 }}>All caught up!</div>
    </div>
  );

  const scoreColor = score ? (score.score >= 85 ? colors.green : score.score >= 60 ? colors.saffron : colors.danger) : colors.muted;

  return (
    <div style={s.screen}>

      {/* Mode Toggle */}
      <div style={{ display: 'flex', gap: 8, marginTop: 16, marginBottom: 16, justifyContent: 'center' }}>
        {[
          { id: 'read_speak', label: '👁 Read & Speak' },
          { id: 'listen_repeat', label: '👂 Listen & Repeat' },
        ].map(m => (
          <button key={m.id} onClick={() => setMode(m.id)} style={{
            padding: '6px 14px', borderRadius: 20, fontSize: 12, fontWeight: 600,
            cursor: 'pointer', border: 'none',
            background: mode === m.id ? colors.saffron : colors.surface2,
            color: mode === m.id ? '#000' : colors.muted,
            fontFamily: "'DM Sans', sans-serif"
          }}>
            {m.label}
          </button>
        ))}
      </div>

      {/* BKT Bar */}
      <div style={{ ...s.card, display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{ fontSize: 11, color: colors.muted, textTransform: 'uppercase', letterSpacing: 1, whiteSpace: 'nowrap' }}>BKT</div>
        <div style={{ flex: 1, height: 6, background: colors.surface2, borderRadius: 3, overflow: 'hidden' }}>
          <div style={{ width: `${word.p_know * 100}%`, height: '100%', background: `linear-gradient(90deg, ${colors.danger}, ${colors.saffron}, ${colors.green})`, borderRadius: 3 }} />
        </div>
        <div style={{ fontSize: 13, color: colors.saffron, fontFamily: "'DM Mono', monospace", minWidth: 40, textAlign: 'right' }}>
          {Math.round(word.p_know * 100)}%
        </div>
      </div>

      {/* Category */}
      <div style={{ textAlign: 'center', marginBottom: 12 }}>
        <span style={{ fontSize: 11, fontWeight: 600, letterSpacing: 1.5, textTransform: 'uppercase', color: colors.saffron, background: colors.saffronDim, padding: '4px 12px', borderRadius: 20, border: '1px solid rgba(255,153,51,0.2)' }}>
          {word.category}
        </span>
      </div>

      {/* Word Card */}
      <div style={{ ...s.card, textAlign: 'center', padding: 32, marginBottom: 16 }}>
        {mode === 'read_speak' ? (
          <>
            <div style={{ fontSize: 13, color: colors.muted, marginBottom: 12, letterSpacing: 1, textTransform: 'uppercase' }}>
              Pronounce this word
            </div>
            <div style={{ fontSize: 56, color: colors.saffron, lineHeight: 1.2, marginBottom: 8 }}>
              {word.hindi}
            </div>
            <div style={{ fontSize: 16, color: colors.muted }}>{word.english}</div>
          </>
        ) : (
          <>
            <div style={{ fontSize: 13, color: colors.muted, marginBottom: 16, letterSpacing: 1, textTransform: 'uppercase' }}>
              Listen then repeat
            </div>
            <button onClick={playAudio} style={{
              fontSize: 48, background: 'none', border: 'none',
              cursor: 'pointer', marginBottom: 8
            }}>🔊</button>
            <div style={{ fontSize: 14, color: colors.muted }}>Tap to hear the word</div>
          </>
        )}
      </div>

      {/* Record Button */}
      {!score && (
        <div style={{ textAlign: 'center', marginBottom: 16 }}>
          <button
            onClick={recording ? stopRecording : startRecording}
            style={{
              width: 80, height: 80, borderRadius: '50%',
              background: recording ? colors.danger : colors.saffron,
              border: 'none', cursor: 'pointer',
              fontSize: 28,
              boxShadow: recording ? `0 0 0 12px rgba(239,68,68,0.2)` : `0 0 0 12px rgba(255,153,51,0.15)`,
              transition: 'all 0.3s',
            }}
          >
            {recording ? '⏹' : '🎤'}
          </button>
          <div style={{ fontSize: 12, color: colors.muted, marginTop: 12 }}>
            {recording ? 'Recording... tap to stop (auto-stops in 4s)' : 'Tap to record'}
          </div>
        </div>
      )}

      {/* Scoring */}
      {scoring && (
        <div style={{ textAlign: 'center', padding: 20, color: colors.muted }}>
          Analyzing pronunciation...
        </div>
      )}

      {/* Score Result */}
      {score && (
        <>
          <div style={{
            ...s.card,
            textAlign: 'center',
            padding: 24,
            border: `1px solid ${scoreColor}30`,
            background: `${scoreColor}10`,
          }}>
            <div style={{ fontSize: 48, fontWeight: 700, color: scoreColor, fontFamily: "'DM Mono', monospace", marginBottom: 8 }}>
              {score.score}%
            </div>
            <div style={{ fontSize: 15, color: scoreColor, marginBottom: 12 }}>
              {score.feedback}
            </div>
            {score.errors.length > 0 && (
              <div style={{ fontSize: 13, color: colors.muted }}>
                {score.errors.slice(0, 2).join(' · ')}
              </div>
            )}
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
            <button onClick={() => setScore(null)} style={{
              padding: 14, background: colors.surface2, color: colors.white,
              border: `1px solid ${colors.border}`, borderRadius: 12,
              fontSize: 14, fontWeight: 600, cursor: 'pointer',
              fontFamily: "'DM Sans', sans-serif"
            }}>
              🔄 Try Again
            </button>
            <button onClick={loadWord} style={{
              padding: 14, background: colors.saffron, color: '#000',
              border: 'none', borderRadius: 12,
              fontSize: 14, fontWeight: 600, cursor: 'pointer',
              fontFamily: "'DM Sans', sans-serif"
            }}>
              Next Word →
            </button>
          </div>
        </>
      )}
    </div>
  );
}