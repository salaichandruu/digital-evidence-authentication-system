import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Eye, Edit3, Plus, Search } from "lucide-react";
import api from "../api/client";
import { Investigation } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const InvestigationListPage: React.FC = () => {
  const [cases, setCases] = useState<Investigation[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [selected, setSelected] = useState<Investigation | null>(null);
  const [editing, setEditing] = useState<Investigation | null>(null);
  const [editStatus, setEditStatus] = useState("");
  const [editTitle, setEditTitle] = useState("");

  const fetchCases = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (search) params.append("search", search);
    if (statusFilter) params.append("status", statusFilter);
    api
      .get(`/investigations/?${params.toString()}`)
      .then((res) => setCases(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchCases();
  }, [statusFilter]);

  const handleSaveEdit = async () => {
    if (!editing) return;
    await api.patch(`/investigations/${editing.id}/`, {
      status: editStatus,
      title: editTitle,
    });
    setEditing(null);
    fetchCases();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">Investigation Case Management</h1>
          <p className="text-xs text-slate-400 mt-0.5">Search, filter, inspect, and update cybercrime investigation cases</p>
        </div>
        <Link
          to="/investigations/new"
          className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold rounded-lg"
        >
          <Plus className="h-4 w-4" /> New Case
        </Link>
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[240px]">
          <Search className="h-4 w-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && fetchCases()}
            placeholder="Search by case ID, title, suspect, victim..."
            className="w-full bg-[#0D1322] border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-xs text-white"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="bg-[#0D1322] border border-slate-800 rounded-lg px-3 py-2 text-xs text-white"
        >
          <option value="">All Statuses</option>
          <option value="OPEN">OPEN</option>
          <option value="IN_PROGRESS">IN PROGRESS</option>
          <option value="UNDER_REVIEW">UNDER REVIEW</option>
          <option value="CLOSED">CLOSED</option>
          <option value="ARCHIVED">ARCHIVED</option>
        </select>
        <button onClick={fetchCases} className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-xs text-white rounded-lg">
          Search
        </button>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-[#0A0F1C] text-slate-400 border-b border-slate-800">
            <tr>
              <th className="px-4 py-3">Case ID</th>
              <th className="px-4 py-3">Title &amp; Category</th>
              <th className="px-4 py-3">Incident Date</th>
              <th className="px-4 py-3">Lead Investigator</th>
              <th className="px-4 py-3">Evidence</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {loading ? (
              <tr><td colSpan={7} className="px-4 py-8 text-center text-slate-500">Loading investigations...</td></tr>
            ) : cases.length === 0 ? (
              <tr><td colSpan={7} className="px-4 py-8 text-center text-slate-500">No investigation cases found.</td></tr>
            ) : (
              cases.map((c) => (
                <tr key={c.id} className="hover:bg-slate-800/30">
                  <td className="px-4 py-3 font-mono text-cyan-400 font-semibold">{c.case_id}</td>
                  <td className="px-4 py-3">
                    <div className="text-white font-medium">{c.title}</div>
                    <div className="text-[11px] text-slate-400">{c.cybercrime_category.replace(/_/g, " ")}</div>
                  </td>
                  <td className="px-4 py-3 text-slate-300">{c.incident_date}</td>
                  <td className="px-4 py-3 text-slate-300">{c.lead_investigator_name}</td>
                  <td className="px-4 py-3 font-mono text-blue-300">{c.evidence_count}</td>
                  <td className="px-4 py-3"><StatusBadge status={c.status} /></td>
                  <td className="px-4 py-3 text-right space-x-2">
                    <button
                      onClick={() => setSelected(c)}
                      className="inline-flex items-center gap-1 px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-200"
                    >
                      <Eye className="h-3.5 w-3.5" /> View
                    </button>
                    <button
                      onClick={() => {
                        setEditing(c);
                        setEditStatus(c.status);
                        setEditTitle(c.title);
                      }}
                      className="inline-flex items-center gap-1 px-2 py-1 rounded bg-blue-600/20 hover:bg-blue-600/30 text-blue-300"
                    >
                      <Edit3 className="h-3.5 w-3.5" /> Edit
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {selected && (
        <div className="fixed inset-0 bg-black/70 z-50 flex items-center justify-center p-4">
          <div className="bg-[#0D1322] border border-slate-700 rounded-xl max-w-xl w-full p-6 space-y-3 text-xs">
            <div className="flex justify-between items-center">
              <h2 className="text-base font-bold text-white">{selected.case_id} — {selected.title}</h2>
              <StatusBadge status={selected.status} />
            </div>
            <p className="text-slate-300 leading-relaxed">{selected.description}</p>
            <div className="grid grid-cols-2 gap-3 pt-2 border-t border-slate-800">
              <div><span className="text-slate-400">Category:</span> <span className="text-white">{selected.cybercrime_category}</span></div>
              <div><span className="text-slate-400">Incident Date:</span> <span className="text-white">{selected.incident_date}</span></div>
              <div><span className="text-slate-400">Suspect Info:</span> <span className="text-white">{selected.suspect_info || "N/A"}</span></div>
              <div><span className="text-slate-400">Victim Info:</span> <span className="text-white">{selected.victim_info || "N/A"}</span></div>
            </div>
            <div className="flex justify-end pt-3">
              <button onClick={() => setSelected(null)} className="px-4 py-2 bg-slate-800 text-white rounded-lg">Close</button>
            </div>
          </div>
        </div>
      )}

      {editing && (
        <div className="fixed inset-0 bg-black/70 z-50 flex items-center justify-center p-4">
          <div className="bg-[#0D1322] border border-slate-700 rounded-xl max-w-md w-full p-6 space-y-4 text-xs">
            <h2 className="text-base font-bold text-white">Update Case {editing.case_id}</h2>
            <div>
              <label className="block text-slate-400 mb-1">Case Title</label>
              <input value={editTitle} onChange={(e) => setEditTitle(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Status</label>
              <select value={editStatus} onChange={(e) => setEditStatus(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white">
                <option value="OPEN">OPEN</option>
                <option value="IN_PROGRESS">IN_PROGRESS</option>
                <option value="UNDER_REVIEW">UNDER_REVIEW</option>
                <option value="CLOSED">CLOSED</option>
                <option value="ARCHIVED">ARCHIVED</option>
              </select>
            </div>
            <div className="flex justify-end gap-2">
              <button onClick={() => setEditing(null)} className="px-4 py-2 bg-slate-800 text-slate-300 rounded-lg">Cancel</button>
              <button onClick={handleSaveEdit} className="px-4 py-2 bg-blue-600 text-white font-semibold rounded-lg">Save Changes</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
