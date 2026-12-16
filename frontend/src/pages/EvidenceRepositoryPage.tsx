import React, { useEffect, useState } from "react";
import { Download, Play, Search, ShieldCheck } from "lucide-react";
import api from "../api/client";
import { EvidenceFile } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const EvidenceRepositoryPage: React.FC = () => {
  const [items, setItems] = useState<EvidenceFile[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [actionMsg, setActionMsg] = useState("");

  const loadEvidence = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (search) params.append("search", search);
    if (category) params.append("file_category", category);
    api
      .get(`/evidence/?${params.toString()}`)
      .then((res) => setItems(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadEvidence();
  }, [category]);

  const handleVerify = async (ev: EvidenceFile) => {
    setActionMsg(`Verifying SHA-256 for ${ev.evidence_id}...`);
    const res = await api.post(`/evidence/${ev.id}/verify/`);
    setActionMsg(`${ev.evidence_id}: ${res.data.status}`);
    loadEvidence();
  };

  const handleAnalyse = async (ev: EvidenceFile) => {
    setActionMsg(`Running forensic pipeline for ${ev.evidence_id}...`);
    try {
      await api.post(`/evidence/${ev.id}/analyse/`);
      setActionMsg(`Completed forensic analysis for ${ev.evidence_id}.`);
    } catch (err: any) {
      setActionMsg(err.response?.data?.detail || "Analysis failed.");
    }
  };

  const handleDownload = async (ev: EvidenceFile) => {
    const res = await api.get(`/evidence/${ev.id}/download/`, { responseType: "blob" });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = ev.original_filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Digital Evidence Repository</h1>
        <p className="text-xs text-slate-400 mt-0.5">All encrypted evidence items with SHA-256 integrity status and forensic actions</p>
      </div>

      {actionMsg && (
        <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/30 text-xs text-blue-300">{actionMsg}</div>
      )}

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="h-4 w-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && loadEvidence()}
            placeholder="Search by Evidence ID, filename, or Case ID..."
            className="w-full bg-[#0D1322] border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-xs text-white"
          />
        </div>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="bg-[#0D1322] border border-slate-800 rounded-lg px-3 py-2 text-xs text-white"
        >
          <option value="">All Categories</option>
          <option value="IMAGE">IMAGE</option>
          <option value="VIDEO">VIDEO</option>
          <option value="AUDIO">AUDIO</option>
          <option value="DOCUMENT">DOCUMENT</option>
          <option value="DATA">DATA</option>
        </select>
        <button onClick={loadEvidence} className="px-4 py-2 bg-slate-800 text-xs text-white rounded-lg">Search</button>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-[#0A0F1C] text-slate-400 border-b border-slate-800">
            <tr>
              <th className="px-4 py-3">Evidence ID</th>
              <th className="px-4 py-3">File &amp; Case</th>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3">SHA-256 (Prefix)</th>
              <th className="px-4 py-3">Integrity</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {loading ? (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-500">Loading evidence...</td></tr>
            ) : items.length === 0 ? (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-500">No evidence files found.</td></tr>
            ) : (
              items.map((ev) => (
                <tr key={ev.id} className="hover:bg-slate-800/30">
                  <td className="px-4 py-3 font-mono text-cyan-400 font-semibold">{ev.evidence_id}</td>
                  <td className="px-4 py-3">
                    <div className="text-white font-medium">{ev.original_filename}</div>
                    <div className="text-[11px] text-slate-400">{ev.case_id} • {(ev.file_size / 1024).toFixed(1)} KB</div>
                  </td>
                  <td className="px-4 py-3 text-slate-300">{ev.file_category}</td>
                  <td className="px-4 py-3 font-mono text-[11px] text-slate-400">
                    {ev.hash_record?.original_hash.slice(0, 16)}...
                  </td>
                  <td className="px-4 py-3"><StatusBadge status={ev.integrity_status} /></td>
                  <td className="px-4 py-3 text-right space-x-1.5 whitespace-nowrap">
                    <button onClick={() => handleVerify(ev)} className="inline-flex items-center gap-1 px-2 py-1 rounded bg-emerald-600/20 text-emerald-300 hover:bg-emerald-600/30">
                      <ShieldCheck className="h-3.5 w-3.5" /> Verify
                    </button>
                    <button onClick={() => handleAnalyse(ev)} className="inline-flex items-center gap-1 px-2 py-1 rounded bg-blue-600/20 text-blue-300 hover:bg-blue-600/30">
                      <Play className="h-3.5 w-3.5" /> Analyse
                    </button>
                    <button onClick={() => handleDownload(ev)} className="inline-flex items-center gap-1 px-2 py-1 rounded bg-slate-800 text-slate-200 hover:bg-slate-700">
                      <Download className="h-3.5 w-3.5" />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
