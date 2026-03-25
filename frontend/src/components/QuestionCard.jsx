export default function QuestionCard({ question, index, answerValue, onAnswerChange, disabled }) {
  return (
    <article className="question-card">
      <div className="question-head">
        <span className="badge">Q{index + 1}</span>
        <span className="type-pill">{question.type}</span>
      </div>
      <p className="prompt">{question.prompt}</p>

      {question.type === "multiple_choice" && (
        <ul className="choice-list">
          {question.choices.map((choice) => (
            <li key={choice.key} className="choice-item">
              <label>
                <input
                  type="radio"
                  name={`q-${question.id}`}
                  value={choice.key}
                  checked={answerValue === choice.key}
                  onChange={(e) => onAnswerChange(e.target.value)}
                  disabled={disabled}
                />
                <span>
                  <strong>{choice.key}.</strong> {choice.text}
                </span>
              </label>
            </li>
          ))}
        </ul>
      )}

      {question.type === "math" && (
        <div className="math-answer">
          <label>
            Answer
            <input
              type="number"
              step="any"
              placeholder="Type your answer"
              value={answerValue}
              onChange={(e) => onAnswerChange(e.target.value)}
              disabled={disabled}
            />
          </label>
        </div>
      )}
    </article>
  );
}
