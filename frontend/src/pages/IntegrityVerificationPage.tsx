import React, { useEffect, useState } from "react";
import { RefreshCw, ShieldAlert, ShieldCheck } from "lucide-react";
import api from "../api/client";
import { EvidenceFile } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const IntegrityVerificationPage: React.FC = () => {
  const [evidenceList, setEvidenceList] = useState<EvidenceFile[]>([]);
  const [selectedId, setSelectedId] = useState<string>("");
  const [verifying, setVerifying] = useState(false);
  const [result, setResult] = useState<any>(null);

  const loadList = () => {
    api.get("/evidence/").then((res) => {
      const list = res.data.results ?? res.data;
      setEvidenceList(list);
      if (list.length > 0 && !selectedId) setSelectedId(String(list[0].id));
    });
  };

  useEffect(() => {
    loadList();
  }, []);

  const selectedEvidence = evidenceList.find((e) => String(e.id) === selectedId);

  const runVerify = async () => {
    if (!selectedId) return;
    setVerifying(true);
    try {
      const res = await api.post(`/evidence/${selectedId}/verify/`);
      setResult(res.data);
      loadList();
    } finally {
      setVerifying(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">SHA-256 Cryptographic Integrity Verification</h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Re-computes SHA-256 digest from encrypted evidence at rest and compares against the immutable original hash
        </p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-4 text-xs">
        <div className="flex flex-wrap gap-3 items-end">
          <div className="flex-1 min-w-[260px]">
            <label className="block text-slate-300 mb-1.5 font-medium">Select Evidence Item</label>
            <select
              value={selectedId}
              onChange={(e) => {
                setSelectedId(e.target.value);
                setResult(null);
              }}
              className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white"
            >
              {evidenceList.map((ev) => (
                <option key={ev.id} value={ev.id}>
                  {ev.evidence_id} — {ev.original_filename} ({ev.case_id})
                </option>
              ))}
            </select>
          </div>
          <button
            onClick={runVerify}
            disabled={verifying || !selectedId}
            className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${verifying ? "animate-spin" : ""}`} />
            {verifying ? "Computing SHA-256..." : "Re-Verify Integrity"}
          </button>
        </div>

        {selectedEvidence && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-slate-800">
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg space-y-1.5">
              <div className="text-slate-400">Stored Original SHA-256</div>
              <div className="font-mono text-[11px] text-cyan-300 break-all">
                {selectedEvidence.hash_record?.original_hash || "N/A"}
              </div>
            </div>
            <div className="bg-[#070B14] border border-slate-800 p-4 rounded-lg space-y-1.5">
              <div className="text-slate-400">AES-256-GCM Encryption Status</div>
              <div className="text-emerald-300 font-medium">
                {selectedEvidence.encryption_record?.algorithm || "AES-256-GCM"} • Decryptions:{" "}
                {selectedEvidence.encryption_record?.decryption_count ?? 0}
              </div>
            </div>
          </div>
        )}
      </div>

      {result && (
        <div
          className={`rounded-xl p-6 border space-y-3 ${
            result.status === "INTEGRITY_VERIFIED"
              ? "bg-emerald-500/10 border-emerald-500/30"
              : "bg-rose-500/10 border-rose-500/30"
          }`}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-base font-bold text-white">
              {result.status === "INTEGRITY_VERIFIED" ? (
                <ShieldCheck className="h-6 w-6 text-emerald-400" />
              ) : (
                <ShieldAlert className="h-6 w-6 text-rose-400" />
              )}
              {result.status.replace(/_/g, " ")}
            </div>
            <StatusBadge status={result.status} />
          </div>
          <div className="text-xs space-y-1.5 font-mono">
            <div className="text-slate-300">Original Hash: <span className="text-white break-all">{result.original_hash}</span></div>
            <div className="text-slate-300">Current Hash:  <span className="text-white break-all">{result.current_hash}</span></div>
            <div className="text-slate-400 font-sans pt-1">
              Verified at {new Date(result.verified_at).toLocaleString()} by {result.verified_by}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
