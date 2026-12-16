import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  FileCheck2,
  FileText,
  FolderKanban,
  Image as ImageIcon,
  Layers,
  ShieldAlert,
  Users,
} from "lucide-react";
import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import api from "../api/client";
import { StatusBadge } from "../components/StatusBadge";

const COLORS = ["#3B82F6", "#06B6D4", "#10B981", "#F59E0B", "#EF4444"];

export const DashboardView: React.FC<{ mode: "admin" | "investigator" }> = ({ mode }) => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    api
      .get(mode === "admin" ? "/dashboard/admin/" : "/dashboard/investigator/")
      .then((res) => setData(res.data))
      .catch((err) => setError(err.response?.data?.detail || "Failed to load dashboard data."))
      .finally(() => setLoading(false));
  }, [mode]);

  if (loading) {
    return <div className="text-sm text-slate-400 py-10 text-center">Loading real-time forensic telemetry...</div>;
  }
  if (error || !data) {
    return <div className="p-4 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">{error}</div>;
  }

  const s = data.stats;
  const cards = [
    { label: "Total Investigations", value: s.total_investigations, icon: FolderKanban, color: "text-blue-400" },
    { label: "Total Evidence Files", value: s.total_evidence, icon: Layers, color: "text-cyan-400" },
    { label: "Integrity Verified", value: s.verified_evidence, icon: FileCheck2, color: "text-emerald-400" },
    { label: "Integrity Mismatches", value: s.integrity_mismatches, icon: ShieldAlert, color: "text-rose-400" },
    { label: "Images Analysed", value: s.images_analysed, icon: ImageIcon, color: "text-indigo-400" },
    { label: "Suspicious Findings", value: s.suspicious_findings, icon: AlertTriangle, color: "text-amber-400" },
    { label: "PDF Reports", value: s.reports_generated, icon: FileText, color: "text-sky-400" },
    ...(mode === "admin" && data.user_stats
      ? [{ label: "Active Investigators", value: data.user_stats.active_investigators, icon: Users, color: "text-violet-400" }]
      : []),
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white">
            {mode === "admin" ? "Admin Command Center" : "Investigator Workspace"}
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Live database statistics across cases, cryptographic verification, and forensic analyses
          </p>
        </div>
        <div className="flex items-center gap-2 text-xs bg-[#0D1322] border border-slate-800 px-3 py-1.5 rounded-lg">
          <span className="text-slate-400">CNN Model:</span>
          <StatusBadge status={data.cnn_model.status} />
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="bg-[#0D1322] border border-slate-800/90 rounded-xl p-4 flex items-center justify-between">
              <div>
                <p className="text-xs text-slate-400">{c.label}</p>
                <p className="text-2xl font-bold text-white mt-1">{c.value}</p>
              </div>
              <div className="h-10 w-10 rounded-lg bg-slate-900 border border-slate-800 flex items-center justify-center">
                <Icon className={`h-5 w-5 ${c.color}`} />
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-white mb-4">Investigation Status Distribution</h2>
          {data.investigation_status_distribution.length === 0 ? (
            <p className="text-xs text-slate-500 py-12 text-center">No investigations recorded yet.</p>
          ) : (
            <div className="h-60">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.investigation_status_distribution}>
                  <XAxis dataKey="status" stroke="#64748B" fontSize={11} />
                  <YAxis stroke="#64748B" fontSize={11} allowDecimals={false} />
                  <Tooltip contentStyle={{ backgroundColor: "#0F172A", borderColor: "#1E293B", fontSize: "12px" }} />
                  <Bar dataKey="count" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-white mb-4">Evidence Type Distribution</h2>
          {data.evidence_type_distribution.length === 0 ? (
            <p className="text-xs text-slate-500 py-12 text-center">No evidence uploaded yet.</p>
          ) : (
            <div className="h-60">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.evidence_type_distribution}
                    dataKey="count"
                    nameKey="file_category"
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    label={({ file_category, count }) => `${file_category} (${count})`}
                  >
                    {data.evidence_type_distribution.map((_: any, idx: number) => (
                      <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: "#0F172A", borderColor: "#1E293B", fontSize: "12px" }} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-white mb-3">Recent Chain of Custody Activities</h2>
          {data.recent_activities.length === 0 ? (
            <p className="text-xs text-slate-500 py-6">No custody activity recorded yet.</p>
          ) : (
            <div className="space-y-2.5">
              {data.recent_activities.map((act: any) => (
                <div key={act.id} className="p-3 rounded-lg bg-[#070B14] border border-slate-800/80 flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-mono text-blue-400">{act.evidence_code}</span>
                      <StatusBadge status={act.action} />
                    </div>
                    <p className="text-xs text-slate-300 mt-1 truncate">{act.details}</p>
                    <p className="text-[11px] text-slate-500 mt-0.5">
                      By {act.actor_name} • {new Date(act.timestamp).toLocaleString()}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-white mb-3">Recent Image Forensic Analyses</h2>
          {data.recent_forensic_analyses.length === 0 ? (
            <p className="text-xs text-slate-500 py-6">No image analyses performed yet.</p>
          ) : (
            <div className="space-y-2.5">
              {data.recent_forensic_analyses.map((item: any) => (
                <div key={item.id} className="p-3 rounded-lg bg-[#070B14] border border-slate-800/80 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-white truncate">
                      {item.evidence_code} — {item.original_filename}
                    </p>
                    <p className="text-[11px] text-slate-400 mt-0.5 truncate">{item.summary}</p>
                  </div>
                  {item.cnn_prediction && <StatusBadge status={item.cnn_prediction.prediction_label} />}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export const AdminDashboardPage: React.FC = () => <DashboardView mode="admin" />;
export const InvestigatorDashboardPage: React.FC = () => <DashboardView mode="investigator" />;
