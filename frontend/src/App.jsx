import { useMemo, useState } from "react";
import QuestionCard from "./components/QuestionCard";

const API_BASE = "/api";

export default function App() {
  const [username, setUsername] = useState("student1");
  const [password, setPassword] = useState("student123");
  const [token, setToken] = useState("");
  const [role, setRole] = useState("");

  const [assessmentId, setAssessmentId] = useState("1");
  const [assessment, setAssessment] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const questionCount = useMemo(() => assessment?.questions?.length ?? 0, [assessment]);

  const authHeaders = token ? { Authorization: `Token ${token}` } : {};

  const login = async () => {
    setError("");
    try {
      const response = await fetch(`${API_BASE}/auth/login/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      if (!response.ok) {
        throw new Error("Login failed.");
      }
      const data = await response.json();
      setToken(data.token);
      setRole(data.role);
    } catch (err) {
      setToken("");
      setRole("");
      setError(err.message);
    }
  };

  const logout = async () => {
    if (!token) {
      return;
    }
    try {
      await fetch(`${API_BASE}/auth/logout/`, {
        method: "POST",
        headers: authHeaders,
      });
    } finally {
      setToken("");
      setRole("");
      setAssessment(null);
      setAnswers({});
      setResult(null);
    }
  };

  const loadAssessment = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch(`${API_BASE}/delivery/assessments/${assessmentId}/`, {
        headers: authHeaders,
      });
      if (!response.ok) {
        throw new Error(`Unable to load assessment ${assessmentId}. Are you logged in as student?`);
      }
      const data = await response.json();
      setAssessment(data);
      setAnswers({});
    } catch (err) {
      setAssessment(null);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const submitAssessment = async () => {
    if (!assessment) {
      return;
    }
    setLoading(true);
    setError("");
    try {
      const payload = {
        session_id: assessment.session_id,
        answers: assessment.questions.map((q) => ({
          question_type: q.type,
          question_id: q.id,
          value: answers[`${q.type}:${q.id}`] ?? "",
        })),
      };

      const response = await fetch(`${API_BASE}/delivery/assessments/${assessment.id}/submit/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...authHeaders,
        },
        body: JSON.stringify(payload),
      });
      if (!response.ok) {
        throw new Error("Submission failed.");
      }
      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-shell">
      <header className="hero">
        <h1>Homework Assessment Studio</h1>
        <p>Author in Django Admin, deliver in React. Supports MCQ and randomized Math questions.</p>
      </header>

      <section className="loader-panel">
        <label htmlFor="username">Username</label>
        <input id="username" value={username} onChange={(e) => setUsername(e.target.value)} />
        <label htmlFor="password">Password</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        <button onClick={login}>Login</button>
        <button onClick={logout}>Logout</button>
        <span>{token ? `Role: ${role}` : "Not logged in"}</span>
      </section>

      <section className="loader-panel">
        <label htmlFor="assessment-id">Assessment ID</label>
        <input
          id="assessment-id"
          value={assessmentId}
          onChange={(e) => setAssessmentId(e.target.value)}
        />
        <button onClick={loadAssessment} disabled={loading}>
          {loading ? "Loading..." : "Load Assessment"}
        </button>
      </section>

      {error && <p className="error-box">{error}</p>}

      {assessment && (
        <main className="assessment-body">
          <section className="assessment-meta">
            <h2>{assessment.title}</h2>
            <p>{assessment.description}</p>
            <span>{questionCount} questions</span>
          </section>
          <section className="questions-grid">
            {assessment.questions.map((question, index) => (
              <QuestionCard
                key={`${question.type}-${question.id}`}
                question={question}
                index={index}
                answerValue={answers[`${question.type}:${question.id}`] ?? ""}
                onAnswerChange={(value) =>
                  setAnswers((prev) => ({ ...prev, [`${question.type}:${question.id}`]: value }))
                }
                disabled={loading}
              />
            ))}
          </section>
          <section className="loader-panel">
            <button onClick={submitAssessment} disabled={loading}>
              {loading ? "Submitting..." : "Submit Assessment"}
            </button>
            {result && (
              <span>
                Score: {result.score}/{result.total}
              </span>
            )}
          </section>
        </main>
      )}
    </div>
  );
}
