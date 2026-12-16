import React, { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export const ProfileSettingsPage: React.FC = () => {
  const { user, refreshProfile } = useAuth();
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");
  const [auditLogs, setAuditLogs] = useState<any[]>([]);

  const { register, handleSubmit } = useForm({
    defaultValues: {
      first_name: user?.first_name || "",
      last_name: user?.last_name || "",
      email: user?.email || "",
      department: user?.investigator_profile?.department || "",
      designation: user?.investigator_profile?.designation || "",
      phone: user?.investigator_profile?.phone || "",
      specialization: user?.investigator_profile?.specialization || "",
    },
  });

  const { register: regPw, handleSubmit: handlePw, reset: resetPw } = useForm<{
    current_password: string;
    new_password: string;
  }>();

  useEffect(() => {
    if (user?.role === "ADMIN") {
      api.get("/custody/audit-logs/").then((res) => setAuditLogs(res.data.results ?? res.data)).catch(() => {});
    }
  }, [user?.role]);

  const onSaveProfile = async (data: any) => {
    setMsg("");
    setErr("");
    try {
      await api.put("/auth/profile/", data);
      await refreshProfile();
      setMsg("Profile updated successfully.");
    } catch (e: any) {
      setErr(JSON.stringify(e.response?.data || "Failed to update profile."));
    }
  };

  const onChangePassword = async (data: { current_password: string; new_password: string }) => {
    setMsg("");
    setErr("");
    try {
      await api.post("/auth/change-password/", data);
      resetPw();
      setMsg("Password changed successfully.");
    } catch (e: any) {
      setErr(JSON.stringify(e.response?.data || "Failed to change password."));
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Profile &amp; System Settings</h1>
        <p className="text-xs text-slate-400 mt-0.5">Manage investigator credentials, profile metadata, and security</p>
      </div>

      {msg && <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-300">{msg}</div>}
      {err && <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300">{err}</div>}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-xs">
        <form onSubmit={handleSubmit(onSaveProfile)} className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 space-y-3">
          <h2 className="text-sm font-semibold text-white">Investigator Profile</h2>
          <input {...register("first_name")} placeholder="First Name" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <input {...register("last_name")} placeholder="Last Name" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <input {...register("email")} placeholder="Email" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <input {...register("department")} placeholder="Department" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <input {...register("designation")} placeholder="Designation" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <input {...register("specialization")} placeholder="Specialization" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <button type="submit" className="px-4 py-2 bg-blue-600 text-white font-semibold rounded-lg">Save Profile</button>
        </form>

        <form onSubmit={handlePw(onChangePassword)} className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 space-y-3 h-fit">
          <h2 className="text-sm font-semibold text-white">Security &amp; Password</h2>
          <input type="password" {...regPw("current_password", { required: true })} placeholder="Current Password" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <input type="password" {...regPw("new_password", { required: true, minLength: 8 })} placeholder="New Password (min 8 chars)" className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
          <button type="submit" className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white font-semibold rounded-lg">Update Password</button>
        </form>
      </div>

      {user?.role === "ADMIN" && (
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 text-xs">
          <h2 className="text-sm font-semibold text-white mb-3">System Audit Logs (Admin Only)</h2>
          <div className="space-y-2 max-h-72 overflow-y-auto">
            {auditLogs.map((log) => (
              <div key={log.id} className="p-2.5 rounded bg-[#070B14] border border-slate-800 flex justify-between">
                <span>
                  <span className="font-mono text-cyan-400">{log.action}</span> • {log.resource_type} ({log.resource_id}) by {log.actor_username}
                </span>
                <span className="text-slate-500">{new Date(log.timestamp).toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
