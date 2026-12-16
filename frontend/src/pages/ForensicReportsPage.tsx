import React, { useEffect, useState } from "react";
import { Download, Eye, FileText, Plus } from "lucide-react";
import api from "../api/client";
import { EvidenceFile, ForensicReport, Investigation } from "../types";

export const ForensicReportsPage: React.FC = () => {
  const [reports, setReports] = useState<ForensicReport[]>([]);
  const [cases, setCases] = useState<Investigation[]>([]);
  const [evidenceList, setEvidenceList] = useState<EvidenceFile[]>([]);
  const [caseId, setCaseId] = useState("");
  const [evidenceId, setEvidenceId] = useState("");
  const [title, setTitle] = useState("Digital Forensic Investigation Report");
  const [conclusions, setConclusions] = useState("");
  const [generating, setGenerating] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const loadReports = () => {
    api.get("/reports/").then((res) => setReports(res.data.results ?? res.data));
  };

  useEffect(() => {
    loadReports();
    api.get("/investigations/").then((res) => {
      const list = res.data.results ?? res.data;
      setCases(list);
      if (list.length > 0) setCaseId(String(list[0].id));
    });
    api.get("/evidence/").then((res) => setEvidenceList(res.data.results ?? res.data));
  }, []);

  const filteredEvidence = evidenceList.filter((e) => String(e.investigation) === caseId);

  const handleGenerate = async () => {
    if (!caseId) return;
    setGenerating(true);
    try {
      await api.post("/reports/generate/", {
        investigation_id: Number(caseId),
        evidence_id: evidenceId ? Number(evidenceId) : null,
        title,
        investigator_conclusions: conclusions,
      });
      setConclusions("");
      loadReports();
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = async (r: ForensicReport, inline: boolean) => {
    const res = await api.get(`/reports/${r.id}/download/${inline ? "?inline=1" : ""}`, {
      responseType: "blob",
    });
    const url = URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
    if (inline) {
      setPreviewUrl(url);
    } else {
      const a = document.createElement("a");
      a.href = url;
      a.download = `${r.report_id}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Forensic PDF Reports (ReportLab)</h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Generate court-ready PDF reports separating automated forensic findings from investigator conclusions
        </p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-4 text-xs">
        <h2 className="text-sm font-semibold text-white flex items-center gap-2">
          <Plus className="h-4 w-4 text-blue-400" /> Generate New Forensic Report
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-slate-300 mb-1.5">Investigation Case</label>
            <select value={caseId} onChange={(e) => { setCaseId(e.target.value); setEvidenceId(""); }} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white">
              {cases.map((c) => <option key={c.id} value={c.id}>{c.case_id} — {c.title}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1.5">Primary Evidence (Optional)</label>
            <select value={evidenceId} onChange={(e) => setEvidenceId(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white">
              <option value="">-- Case Summary Only --</option>
              {filteredEvidence.map((e) => <option key={e.id} value={e.id}>{e.evidence_id} — {e.original_filename}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-slate-300 mb-1.5">Report Title</label>
            <input value={title} onChange={(e) => setTitle(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          </div>
        </div>
        <div>
          <label className="block text-slate-300 mb-1.5">Investigator Observations &amp; Conclusions</label>
          <textarea
            value={conclusions}
            onChange={(e) => setConclusions(e.target.value)}
            rows={3}
            placeholder="Enter human investigator findings, contextual interpretation, and conclusions..."
            className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white"
          />
        </div>
        <button onClick={handleGenerate} disabled={generating || !caseId} className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center gap-2">
          <FileText className="h-4 w-4" /> {generating ? "Generating PDF..." : "Generate PDF Report"}
        </button>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-[#0A0F1C] text-slate-400 border-b border-slate-800">
            <tr>
              <th className="px-4 py-3">Report ID</th>
              <th className="px-4 py-3">Title &amp; Case</th>
              <th className="px-4 py-3">Evidence</th>
              <th className="px-4 py-3">Generated By</th>
              <th className="px-4 py-3">Date</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {reports.length === 0 ? (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-500">No reports generated yet.</td></tr>
            ) : (
              reports.map((r) => (
                <tr key={r.id} className="hover:bg-slate-800/30">
                  <td className="px-4 py-3 font-mono text-cyan-400 font-semibold">{r.report_id}</td>
                  <td className="px-4 py-3">
                    <div className="text-white font-medium">{r.title}</div>
                    <div className="text-[11px] text-slate-400">{r.case_id}</div>
                  </td>
                  <td className="px-4 py-3 font-mono text-slate-300">{r.evidence_code || "Case-level"}</td>
                  <td className="px-4 py-3 text-slate-300">{r.generated_by_name}</td>
                  <td className="px-4 py-3 text-slate-400">{new Date(r.generated_at).toLocaleString()}</td>
                  <td className="px-4 py-3 text-right space-x-2">
                    <button onClick={() => handleDownload(r, true)} className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-200">
                      <Eye className="h-3.5 w-3.5" /> Preview
                    </button>
                    <button onClick={() => handleDownload(r, false)} className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-blue-600/20 hover:bg-blue-600/30 text-blue-300">
                      <Download className="h-3.5 w-3.5" /> Download
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {previewUrl && (
        <div className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4">
          <div className="bg-[#0D1322] border border-slate-700 rounded-xl w-full max-w-4xl h-[85vh] flex flex-col">
            <div className="p-3 border-b border-slate-800 flex justify-between items-center">
              <span className="text-sm font-semibold text-white">Forensic PDF Preview</span>
              <button
                onClick={() => {
                  URL.revokeObjectURL(previewUrl);
                  setPreviewUrl(null);
                }}
                className="px-3 py-1 bg-slate-800 text-xs text-white rounded"
              >
                Close
              </button>
            </div>
            <iframe src={previewUrl} title="PDF Preview" className="flex-1 w-full bg-white rounded-b-xl" />
          </div>
        </div>
      )}
    </div>
  );
};
