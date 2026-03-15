'use client';

import { useMemo, useState, FormEvent } from 'react';

type DiceType = 4 | 6 | 8 | 10 | 12 | 20;

interface RollResult {
  id: number;
  dice: DiceType;
  value: number;
}

interface ParsedTerm {
  count: number;
  dice: DiceType;
}

const DICE_OPTIONS: DiceType[] = [4, 6, 8, 10, 12, 20];

const styles = {
  container: { border: '1px solid #ccc', borderRadius: '6px', padding: '1rem' },
  buttonsRow: { display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '1rem' },
  formulaForm: { display: 'flex', gap: '0.5rem', marginBottom: '1rem' },
  formulaInput: { flex: 1, padding: '0.5rem' },
  errorText: { color: 'red' },
  historyList: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '0.5rem',
    listStyle: 'none',
    paddingLeft: 0,
    margin: 0,
  },
  historyItem: {
    border: '1px solid #ddd',
    borderRadius: '4px',
    padding: '0.25rem 0.5rem',
  },
} as const;

export default function DiceRoller() {
  const [results, setResults] = useState<RollResult[]>([]);
  const [formula, setFormula] = useState<string>('');
  const [error, setError] = useState<string>('');
  const [lastSummary, setLastSummary] = useState<string>('');

  const rollSingleDie = (dice: DiceType): number => Math.floor(Math.random() * dice) + 1;

  const parseFormula = (value: string): ParsedTerm[] => {
    const cleanedValue = value.replace(/\s+/g, '');
    if (!cleanedValue) {
      throw new Error('Insert a formula, for example: 4d8 + 3d6');
    }

    const terms = cleanedValue.split('+');
    const parsedTerms: ParsedTerm[] = [];

    for (const term of terms) {
      const match = term.match(/^(\d+)d(4|6|8|10|12|20)$/i);

      if (!match) {
        throw new Error('Invalid format. Use terms like 4d8 + 3d6');
      }

      parsedTerms.push({
        count: Number(match[1]),
        dice: Number(match[2]) as DiceType,
      });
    }

    return parsedTerms;
  };

  const rollDice = (dice: DiceType) => {
    setError('');
    const value = rollSingleDie(dice);
    const roll: RollResult = {
      id: Date.now() + Math.floor(Math.random() * 1000),
      dice,
      value,
    };

    setResults((previousResults) => [roll, ...previousResults]);
    setLastSummary(`d${dice} = ${value}`);
  };

  const rollByFormula = () => {
    setError('');

    try {
      const parsedTerms = parseFormula(formula);
      const generatedResults: RollResult[] = [];
      const summaryParts: string[] = [];

      parsedTerms.forEach((term, termIndex) => {
        const values: number[] = [];

        for (let index = 0; index < term.count; index += 1) {
          const value = rollSingleDie(term.dice);
          values.push(value);
          generatedResults.push({
            id: Date.now() + termIndex * 1000 + index,
            dice: term.dice,
            value,
          });
        }

        const termTotal = values.reduce((accumulator, current) => accumulator + current, 0);
        summaryParts.push(`${term.count}d${term.dice} [${values.join(', ')}] = ${termTotal}`);
      });

      const fullTotal = generatedResults.reduce((accumulator, current) => accumulator + current.value, 0);

      setResults((previousResults) => [...generatedResults.reverse(), ...previousResults]);
      setLastSummary(`${summaryParts.join(' + ')} | Total = ${fullTotal}`);
      setFormula('');
    } catch (parseError) {
      const message = parseError instanceof Error ? parseError.message : 'Invalid formula';
      setError(message);
    }
  };

  const handleFormulaSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    rollByFormula();
  };

  const resetResults = () => {
    setResults([]);
    setLastSummary('');
    setError('');
    setFormula('');
  };

  const latestResult = useMemo(() => results[0], [results]);
  const historyTotal = useMemo(
    () => results.reduce((accumulator, current) => accumulator + current.value, 0),
    [results],
  );

  return (
    <div style={styles.container}>
      <h2>Dice Roller</h2>

      <div style={styles.buttonsRow}>
        {DICE_OPTIONS.map((dice) => (
          <button key={dice} type="button" onClick={() => rollDice(dice)}>
            d{dice}
          </button>
        ))}
        <button type="button" onClick={resetResults}>
          Reset
        </button>
      </div>

      <form onSubmit={handleFormulaSubmit} style={styles.formulaForm}>
        <input
          type="text"
          value={formula}
          onChange={(event) => setFormula(event.target.value)}
          placeholder="Example: 4d8 + 3d6"
          style={styles.formulaInput}
        />
        <button type="submit">
          Roll Formula
        </button>
      </form>

      {error && <p style={styles.errorText}>{error}</p>}

      {lastSummary && (
        <p>
          Last roll: <strong>{lastSummary}</strong>
        </p>
      )}

      {latestResult ? (
        <p>
          Last result: <strong>d{latestResult.dice}</strong> = <strong>{latestResult.value}</strong>
        </p>
      ) : (
        <p>No rolls yet.</p>
      )}

      {results.length > 0 && (
        <div>
          <h3>Roll history (Total: {historyTotal})</h3>
          <ul style={styles.historyList}>
            {results.map((result) => (
              <li key={result.id} style={styles.historyItem}>
                d{result.dice}: {result.value}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
