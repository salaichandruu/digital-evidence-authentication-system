import React, { useEffect, useState } from "react";
import { Link2, Search } from "lucide-react";
import api from "../api/client";
import { ChainOfCustodyRecord } from "../types";
import { StatusBadge } from "../components/StatusBadge";

export const ChainOfCustodyPage: React.FC = () => {
  const [records, setRecords] = useState<ChainOfCustodyRecord[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  const loadCustody = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (search) params.append("search", search);
    api
      .get(`/custody/?${params.toString()}`)
      .then((res) => setRecords(res.data.results ?? res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadCustody();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Immutable Chain of Custody Ledger</h1>
        <p className="text-xs text-slate-400 mt-0.5">Append-only cryptographic audit trail linking every evidence action</p>
      </div>

      <div className="flex gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && loadCustody()}
            placeholder="Filter by Evidence ID, Case ID, actor, or details..."
            className="w-full bg-[#0D1322] border border-slate-800 rounded-lg pl-9 pr-3 py-2 text-xs text-white"
          />
        </div>
        <button onClick={loadCustody} className="px-4 py-2 bg-slate-800 text-xs text-white rounded-lg">Filter</button>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 space-y-3">
        {loading ? (
          <div className="text-xs text-slate-500 py-8 text-center">Loading custody ledger...</div>
        ) : records.length === 0 ? (
          <div className="text-xs text-slate-500 py-8 text-center">No custody records yet.</div>
        ) : (
          records.map((r) => (
            <div key={r.id} className="p-4 rounded-lg bg-[#070B14] border border-slate-800 space-y-1.5 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Link2 className="h-4 w-4 text-blue-400" />
                  <span className="font-mono text-cyan-400 font-semibold">{r.evidence_code}</span>
                  <span className="text-slate-500">({r.case_id})</span>
                  <StatusBadge status={r.action} />
                </div>
                <span className="text-slate-400">{new Date(r.timestamp).toLocaleString()}</span>
              </div>
              <p className="text-slate-200">{r.details}</p>
              <div className="flex flex-wrap justify-between text-[11px] text-slate-500 pt-1">
                <span>Actor: {r.actor_name} ({r.actor_role})</span>
                <span className="font-mono">Record Hash: {r.record_hash.slice(0, 20)}...</span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
