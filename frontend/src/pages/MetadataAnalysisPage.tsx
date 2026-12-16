import React, { useEffect, useState } from "react";
import { FileSearch } from "lucide-react";
import api from "../api/client";
import { EvidenceFile, MetadataAnalysis } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const MetadataAnalysisPage: React.FC = () => {
  const [evidenceList, setEvidenceList] = useState<EvidenceFile[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<MetadataAnalysis | null>(null);

  useEffect(() => {
    api.get("/evidence/").then((res) => {
      const list = res.data.results ?? res.data;
      setEvidenceList(list);
      if (list.length > 0) setSelectedId(String(list[0].id));
    });
    api.get("/forensics/metadata-analysis/history/").then((res) => {
      const list = res.data.results ?? res.data;
      if (list.length > 0) setResult(list[0]);
    });
  }, []);

  const runMetadata = async () => {
    if (!selectedId) return;
    setRunning(true);
    try {
      const res = await api.post("/forensics/metadata-analysis/", { evidence_id: Number(selectedId) });
      setResult(res.data);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Metadata &amp; Isolation Forest Anomaly Analysis</h1>
        <p className="text-xs text-slate-400 mt-0.5">Extracts EXIF/file properties and evaluates numerical anomalies via Scikit-Learn Isolation Forest</p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 flex flex-wrap gap-4 items-end text-xs">
        <div className="flex-1 min-w-[240px]">
          <label className="block text-slate-300 mb-1.5 font-medium">Select Any Evidence File</label>
          <select value={selectedId} onChange={(e) => setSelectedId(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            {evidenceList.map((e) => <option key={e.id} value={e.id}>{e.evidence_id} — {e.original_filename} ({e.file_category})</option>)}
          </select>
        </div>
        <button onClick={runMetadata} disabled={running || !selectedId} className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center gap-2">
          <FileSearch className="h-4 w-4" /> {running ? "Analysing Metadata..." : "Extract & Run Isolation Forest"}
        </button>
      </div>

      {result && (
        <div className="space-y-5">
          {result.anomaly_result && (
            <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-bold text-white">Isolation Forest Anomaly Assessment</h2>
                <StatusBadge status={result.anomaly_result.is_anomaly ? "CRITICAL" : "INFO"} />
              </div>
              <div className="font-mono text-cyan-300">Anomaly Score: {result.anomaly_result.anomaly_score}</div>
              <p className="text-slate-300">{result.anomaly_result.explanation}</p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
                <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg">
                  <div className="text-emerald-400 font-semibold mb-1.5">Normal Observations</div>
                  <ul className="list-disc list-inside space-y-1 text-slate-300">
                    {result.anomaly_result.normal_observations.map((o, i) => <li key={i}>{o}</li>)}
                  </ul>
                </div>
                <div className="bg-[#070B14] border border-slate-800 p-3 rounded-lg">
                  <div className="text-amber-400 font-semibold mb-1.5">Unusual Observations</div>
                  {result.anomaly_result.unusual_observations.length === 0 ? (
                    <p className="text-slate-500">None detected.</p>
                  ) : (
                    <ul className="list-disc list-inside space-y-1 text-slate-300">
                      {result.anomaly_result.unusual_observations.map((o, i) => <li key={i}>{o}</li>)}
                    </ul>
                  )}
                </div>
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5 text-xs">
            <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-white mb-3">Extracted File &amp; Media Metadata</h3>
              <pre className="bg-[#070B14] border border-slate-800 p-3 rounded-lg overflow-x-auto text-slate-300 font-mono text-[11px]">
                {JSON.stringify({ ...result.file_properties, ...result.extracted_metadata }, null, 2)}
              </pre>
            </div>
            <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5">
              <h3 className="text-sm font-semibold text-white mb-3">EXIF Tags</h3>
              <pre className="bg-[#070B14] border border-slate-800 p-3 rounded-lg overflow-x-auto text-slate-300 font-mono text-[11px]">
                {Object.keys(result.exif_data).length > 0 ? JSON.stringify(result.exif_data, null, 2) : "No EXIF tags present."}
              </pre>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
