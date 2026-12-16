import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { Lock, ShieldCheck, User as UserIcon, AlertCircle } from "lucide-react";
import { motion } from "framer-motion";
import { useAuth } from "../context/AuthContext";

interface LoginForm {
  username: string;
  password: string;
}

export const LoginPage: React.FC = () => {
  const { user, loading, login } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const {
    register,
    handleSubmit,
    formState: { isSubmitting },
  } = useForm<LoginForm>();

  useEffect(() => {
    if (!loading && user) {
      navigate(user.role === "ADMIN" ? "/admin-dashboard" : "/dashboard", { replace: true });
    }
  }, [user, loading, navigate]);

  const onSubmit = async (data: LoginForm) => {
    setError("");
    try {
      const loggedUser = await login(data.username.trim(), data.password);
      navigate(loggedUser.role === "ADMIN" ? "/admin-dashboard" : "/dashboard", { replace: true });
    } catch (err: any) {
      if (!err.response) {
        setError("Unable to reach authentication server. Please check your connection.");
        return;
      }
      const resData = err.response.data;
      const message =
        resData?.detail ||
        resData?.non_field_errors?.[0] ||
        resData?.username?.[0] ||
        resData?.password?.[0] ||
        "Invalid credentials or inactive account.";
      setError(message);
    }
  };

  return (
    <div className="min-h-screen bg-[#070B14] flex items-center justify-center p-4 relative overflow-hidden">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(37,99,235,0.14),transparent_45%)] pointer-events-none" />
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md bg-[#0D1322] border border-slate-800 rounded-2xl p-8 shadow-2xl relative z-10"
      >
        <div className="flex flex-col items-center text-center mb-8">
          <div className="h-14 w-14 rounded-2xl bg-blue-600/20 border border-blue-500/40 flex items-center justify-center mb-4">
            <ShieldCheck className="h-8 w-8 text-blue-400" />
          </div>
          <h1 className="text-xl font-bold text-white tracking-tight">Digital Forensic Platform</h1>
          <p className="text-xs text-slate-400 mt-1.5">
            Integrated SHA-256 &amp; CNN Evidence Authentication System
          </p>
        </div>

        {error && (
          <div className="mb-5 p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 flex items-center gap-2 text-xs text-rose-300">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Username or Email</label>
            <div className="relative">
              <UserIcon className="h-4 w-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                {...register("username", { required: true })}
                placeholder="Enter username or email"
                className="w-full bg-[#070B14] border border-slate-700 rounded-lg pl-9 pr-3 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1.5">Password</label>
            <div className="relative">
              <Lock className="h-4 w-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                {...register("password", { required: true })}
                placeholder="Enter password"
                className="w-full bg-[#070B14] border border-slate-700 rounded-lg pl-9 pr-3 py-2.5 text-sm text-white focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold py-2.5 rounded-lg text-sm transition-colors mt-2"
          >
            {isSubmitting ? "Authenticating..." : "Sign In to Forensic Lab"}
          </button>
        </form>

        <div className="mt-6 pt-5 border-t border-slate-800/80 text-center text-[11px] text-slate-500">
          Authorized Law Enforcement &amp; Cybercrime Investigators Only. All actions are logged.
        </div>
      </motion.div>
    </div>
  );
};
