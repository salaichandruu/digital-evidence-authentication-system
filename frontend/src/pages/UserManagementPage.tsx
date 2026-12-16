import React, { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { Plus, UserCheck, UserX } from "lucide-react";
import api from "../api/client";
import { User } from "../types";
import { StatusBadge } from "../components/StatusBadge";

interface CreateUserForm {
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: "ADMIN" | "INVESTIGATOR";
  password: string;
  badge_number: string;
  department: string;
  designation: string;
}

export const UserManagementPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [error, setError] = useState("");
  const { register, handleSubmit, reset } = useForm<CreateUserForm>({
    defaultValues: { role: "INVESTIGATOR", department: "Cyber Crime Unit", designation: "Digital Forensic Investigator" },
  });

  const loadUsers = () => {
    setLoading(true);
    api
      .get("/auth/users/")
      .then((res) => setUsers(res.data.results ?? res.data))
      .catch((err) => setError(err.response?.data?.detail || "Failed to load users."))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadUsers();
  }, []);

  const onCreate = async (data: CreateUserForm) => {
    setError("");
    try {
      await api.post("/auth/users/", data);
      reset();
      setShowModal(false);
      loadUsers();
    } catch (err: any) {
      setError(JSON.stringify(err.response?.data || "Failed to create user."));
    }
  };

  const toggleActive = async (u: User) => {
    try {
      await api.patch(`/auth/users/${u.id}/`, { is_active: !u.is_active });
      loadUsers();
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to update user.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">User &amp; Investigator Management</h1>
          <p className="text-xs text-slate-400 mt-0.5">Create, manage, activate, and deactivate forensic accounts</p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold rounded-lg"
        >
          <Plus className="h-4 w-4" /> Create Account
        </button>
      </div>

      {error && <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300">{error}</div>}

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-[#0A0F1C] text-slate-400 border-b border-slate-800">
            <tr>
              <th className="px-4 py-3">User</th>
              <th className="px-4 py-3">Badge</th>
              <th className="px-4 py-3">Role</th>
              <th className="px-4 py-3">Department</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {loading ? (
              <tr><td colSpan={6} className="px-4 py-6 text-center text-slate-500">Loading users...</td></tr>
            ) : (
              users.map((u) => (
                <tr key={u.id} className="hover:bg-slate-800/30">
                  <td className="px-4 py-3">
                    <div className="font-semibold text-white">{u.full_name}</div>
                    <div className="text-slate-400">{u.username} • {u.email}</div>
                  </td>
                  <td className="px-4 py-3 font-mono text-cyan-400">{u.investigator_profile?.badge_number || "N/A"}</td>
                  <td className="px-4 py-3"><StatusBadge status={u.role} /></td>
                  <td className="px-4 py-3 text-slate-300">{u.investigator_profile?.department || "-"}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={u.is_active ? "ACTIVE" : "INACTIVE"} />
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button
                      onClick={() => toggleActive(u)}
                      className={`inline-flex items-center gap-1 px-2.5 py-1 rounded text-xs font-medium ${
                        u.is_active
                          ? "bg-rose-500/15 text-rose-300 hover:bg-rose-500/25"
                          : "bg-emerald-500/15 text-emerald-300 hover:bg-emerald-500/25"
                      }`}
                    >
                      {u.is_active ? <><UserX className="h-3.5 w-3.5" /> Deactivate</> : <><UserCheck className="h-3.5 w-3.5" /> Activate</>}
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/70 z-50 flex items-center justify-center p-4">
          <div className="bg-[#0D1322] border border-slate-700 rounded-xl max-w-lg w-full p-6">
            <h2 className="text-base font-bold text-white mb-4">Create Investigator / Admin Account</h2>
            <form onSubmit={handleSubmit(onCreate)} className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <input {...register("username", { required: true })} placeholder="Username" className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
              <input {...register("email", { required: true })} type="email" placeholder="Email" className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
              <input {...register("first_name", { required: true })} placeholder="First Name" className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
              <input {...register("last_name", { required: true })} placeholder="Last Name" className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
              <select {...register("role")} className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white">
                <option value="INVESTIGATOR">INVESTIGATOR</option>
                <option value="ADMIN">ADMIN</option>
              </select>
              <input {...register("password", { required: true, minLength: 8 })} type="password" placeholder="Password (min 8 chars)" className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
              <input {...register("badge_number")} placeholder="Badge Number (optional)" className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
              <input {...register("department")} placeholder="Department" className="bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white" />
              <div className="sm:col-span-2 flex justify-end gap-2 mt-3">
                <button type="button" onClick={() => setShowModal(false)} className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300">Cancel</button>
                <button type="submit" className="px-4 py-2 rounded-lg bg-blue-600 text-white font-semibold">Create</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
