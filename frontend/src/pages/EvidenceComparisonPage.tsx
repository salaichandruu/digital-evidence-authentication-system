import React, { useEffect, useState } from "react";
import { GitCompare } from "lucide-react";
import api from "../api/client";
import { EvidenceComparison, EvidenceFile } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const EvidenceComparisonPage: React.FC = () => {
  const [evidenceList, setEvidenceList] = useState<EvidenceFile[]>([]);
  const [idA, setIdA] = useState("");
  const [idB, setIdB] = useState("");
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<EvidenceComparison | null>(null);

  useEffect(() => {
    api.get("/evidence/").then((res) => {
      const list = res.data.results ?? res.data;
      setEvidenceList(list);
      if (list.length > 0) setIdA(String(list[0].id));
      if (list.length > 1) setIdB(String(list[1].id));
    });
  }, []);

  const runCompare = async () => {
    if (!idA || !idB) return;
    setRunning(true);
    try {
      const res = await api.post("/forensics/compare/", {
        evidence_a_id: Number(idA),
        evidence_b_id: Number(idB),
      });
      setResult(res.data);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Cross-Evidence Forensic Comparison</h1>
        <p className="text-xs text-slate-400 mt-0.5">Compare SHA-256 hashes, pHash visual similarity, ELA delta, metadata, and video properties</p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 grid grid-cols-1 md:grid-cols-3 gap-4 items-end text-xs">
        <div>
          <label className="block text-slate-300 mb-1.5 font-medium">Evidence A</label>
          <select value={idA} onChange={(e) => setIdA(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            {evidenceList.map((e) => <option key={e.id} value={e.id}>{e.evidence_id} — {e.original_filename}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-slate-300 mb-1.5 font-medium">Evidence B</label>
          <select value={idB} onChange={(e) => setIdB(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            {evidenceList.map((e) => <option key={e.id} value={e.id}>{e.evidence_id} — {e.original_filename}</option>)}
          </select>
        </div>
        <button onClick={runCompare} disabled={running || !idA || !idB} className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center justify-center gap-2">
          <GitCompare className="h-4 w-4" /> {running ? "Comparing..." : "Compare Evidence"}
        </button>
      </div>

      {result && (
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-4 text-xs">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-white">{result.evidence_a_code} vs {result.evidence_b_code}</h2>
            <StatusBadge status={result.sha256_match ? "INTEGRITY_VERIFIED" : "WARNING"} />
          </div>
          <p className="text-slate-300">{result.comparison_summary}</p>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg">
              <div className="text-slate-400">SHA-256 Bitwise Match</div>
              <div className="text-base font-bold text-white mt-1">{result.sha256_match ? "IDENTICAL" : "DIFFERENT"}</div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg">
              <div className="text-slate-400">pHash Similarity</div>
              <div className="text-base font-bold text-cyan-300 mt-1">{result.phash_similarity !== null ? `${result.phash_similarity}%` : "N/A"}</div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg">
              <div className="text-slate-400">ELA Mean Delta</div>
              <div className="text-base font-bold text-white mt-1">{result.ela_diff_score !== null ? result.ela_diff_score : "N/A"}</div>
            </div>
          </div>

          <div>
            <h3 className="text-slate-300 font-semibold mb-2">Metadata Differences</h3>
            <pre className="bg-[#070B14] border border-slate-800 p-3 rounded-lg overflow-x-auto text-slate-300 font-mono text-[11px]">
              {JSON.stringify(result.metadata_differences, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};
