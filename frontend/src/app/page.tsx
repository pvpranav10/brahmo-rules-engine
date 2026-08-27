"use client";

import { useEffect, useState } from "react";

type User = {
  id: string;
  name: string;
  role: string;
  department: string;
  org_id: string;
  ceiling_level: number;
  write_ceiling?: number | null;
  compliance_clearance?: string[];
};

type Node = {
  id: string;
  title: string;
  type: string;
  importance: number;
  zone: number;
  level_number?: number | null;
  distance_from_entry?: number | null;
  department?: string | null;
};

type PipelineResult = {
  entry_point: string | null;
  candidate_set: Node[];
  funnel: Record<string, number>;
};

const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:8000";

const funnelStages = [
  ["after_bfs", "BFS reachable"],
  ["after_zone2", "Zone 2 added"],
  ["after_check1_isolation", "Isolation"],
  ["after_check2_compliance", "Compliance"],
  ["after_check3_permission", "Permission"],
  ["after_check4_temporal", "Temporal"],
  ["after_check5_derivability", "Derivability"],
] as const;

export default function Home() {
  const [users, setUsers] = useState<User[]>([]);
  const [selectedUserId, setSelectedUserId] = useState("");
  const [result, setResult] = useState<PipelineResult | null>(null);
  const [loadingUsers, setLoadingUsers] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadUsers() {
      try {
        const response = await fetch(`${backendUrl}/users`);
        if (!response.ok) throw new Error("Unable to load users");
        const data: User[] = await response.json();
        setUsers(data);
        if (data.length > 0) setSelectedUserId(data[0].id);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load users");
      } finally {
        setLoadingUsers(false);
      }
    }

    loadUsers();
  }, []);

  const selectedUser = users.find((user) => user.id === selectedUserId);

  async function runPipeline() {
    if (!selectedUser) return;
    setRunning(true);
    setError("");
    try {
      const response = await fetch(`${backendUrl}/candidateSet`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          org_id: selectedUser.org_id,
          role: selectedUser.role,
          ceiling_level: selectedUser.ceiling_level,
          dept: selectedUser.department,
          write_ceiling: selectedUser.write_ceiling,
          compliance_clearing: selectedUser.compliance_clearance ?? [],
        }),
      });
      if (!response.ok) throw new Error("Pipeline request failed");
      setResult(await response.json());
    } catch (runError) {
      setError(runError instanceof Error ? runError.message : "Pipeline request failed");
    } finally {
      setRunning(false);
    }
  }

  const finalCount = result?.funnel.after_check5_derivability ?? 0;
  const maxCount = result?.funnel.after_zone2 || 1;

  return (
    <main className="shell">
      <header className="topbar">
        <div className="brand-mark">B</div>
        <div>
          <p className="eyebrow">Knowledge infrastructure / L2</p>
          <h1>BRAHMO Rules Engine</h1>
        </div>
        <div className="status-pill"><span /> ZERO LLM</div>
      </header>

      <section className="hero-grid">
        <div className="intro">
          <p className="eyebrow accent">Deterministic access control</p>
          <h2>See only what this user should see.</h2>
          <p className="lede">Traverse the knowledge DAG, inject global safeguards, and filter the candidate set through five security checks.</p>
        </div>
        <div className="run-panel">
          <label htmlFor="user-select">Session identity</label>
          <select id="user-select" value={selectedUserId} onChange={(event) => setSelectedUserId(event.target.value)} disabled={loadingUsers || running}>
            {loadingUsers && <option>Loading users...</option>}
            {!loadingUsers && users.length === 0 && <option>No users found</option>}
            {users.map((user) => <option key={user.id} value={user.id}>{user.name} / {user.role}</option>)}
          </select>
          {selectedUser && (
            <div className="identity-meta">
              <span>{selectedUser.department}</span>
              <span>ceiling L{selectedUser.ceiling_level}</span>
              <span>{selectedUser.compliance_clearance?.length ? "cleared" : "standard clearance"}</span>
            </div>
          )}
          <button className="run-button" onClick={runPipeline} disabled={!selectedUser || running}>
            {running ? "Running pipeline..." : "Run pipeline"}<span aria-hidden="true">↗</span>
          </button>
        </div>
      </section>

      {error && <div className="error-banner">{error}. Check that the FastAPI server is running at {backendUrl}.</div>}

      <section className="metrics" aria-label="Pipeline summary">
        <div className="metric"><span>Graph</span><strong>{result?.funnel.total_nodes ?? "--"}</strong><small>total nodes</small></div>
        <div className="metric"><span>Reach</span><strong>{result?.funnel.after_bfs ?? "--"}</strong><small>hierarchy nodes</small></div>
        <div className="metric"><span>Global</span><strong>{result?.funnel.after_zone2 ?? "--"}</strong><small>after Zone 2</small></div>
        <div className="metric featured"><span>Candidate set</span><strong>{result ? finalCount : "--"}</strong><small>safe to compose</small></div>
      </section>

      <section className="content-grid">
        <div className="funnel-section panel">
          <div className="section-heading"><div><p className="eyebrow">Sequential filter</p><h3>Pipeline funnel</h3></div><span className="stage-count">{result ? `${finalCount} survivors` : "Awaiting run"}</span></div>
          <div className="funnel-list">
            {funnelStages.map(([key, label], index) => {
              const count = result?.funnel[key] ?? 0;
              return <div className="funnel-row" key={key}>
                <div className="funnel-label"><span className="step-number">0{index + 1}</span><span>{label}</span></div>
                <div className="bar-track"><div className={`bar-fill ${index === funnelStages.length - 1 ? "last" : ""}`} style={{ width: result ? `${Math.max((count / maxCount) * 100, count ? 4 : 0)}%` : "0%" }} /></div>
                <strong>{result ? count : "--"}</strong>
              </div>;
            })}
          </div>
        </div>

        <div className="details panel">
          <div className="section-heading"><div><p className="eyebrow">Session context</p><h3>Access snapshot</h3></div><span className="lock-icon">◈</span></div>
          {selectedUser ? <div className="snapshot-list">
            <div><span>Entry point</span><strong>{result?.entry_point ?? "Run to resolve"}</strong></div>
            <div><span>Organization</span><strong>{selectedUser.org_id}</strong></div>
            <div><span>Permission ceiling</span><strong>Level {selectedUser.ceiling_level}</strong></div>
            <div><span>Compliance</span><strong>{selectedUser.compliance_clearance?.join(", ") || "No elevated clearance"}</strong></div>
          </div> : <p className="empty-copy">User profiles will appear here when the backend is available.</p>}
        </div>
      </section>

      <section className="candidates panel">
        <div className="section-heading"><div><p className="eyebrow">Output contract</p><h3>Candidate set</h3></div><span className="result-count">{result ? `${finalCount} nodes` : "No result"}</span></div>
        {!result && <div className="empty-state"><span>◎</span><p>Select a session identity and run the pipeline to inspect permitted knowledge.</p></div>}
        {result && result.candidate_set.length === 0 && <div className="empty-state"><span>—</span><p>No nodes survived all five checks.</p></div>}
        {result && result.candidate_set.length > 0 && <div className="table-wrap"><table><thead><tr><th>Node</th><th>Type</th><th>Level</th><th>Distance</th><th>Importance</th><th>Zone</th></tr></thead><tbody>{result.candidate_set.map((node) => <tr key={node.id}><td><strong>{node.title}</strong><small>{node.id}{node.department ? ` · ${node.department}` : ""}</small></td><td><span className={`type-tag ${node.type.toLowerCase()}`}>{node.type.replace("_", " ")}</span></td><td>L{node.level_number ?? "--"}</td><td>{node.distance_from_entry === null || node.distance_from_entry === undefined ? "Global" : node.distance_from_entry}</td><td>{node.importance.toFixed(2)}</td><td><span className={`zone-tag ${node.zone === 2 ? "global" : "local"}`}>{node.zone === 2 ? "GLOBAL" : "LOCAL"}</span></td></tr>)}</tbody></table></div>}
      </section>
      <footer><span>BRAHMO / Rules Engine</span><span>Structural reach + policy checks + silent exclusion</span></footer>
    </main>
  );
}
