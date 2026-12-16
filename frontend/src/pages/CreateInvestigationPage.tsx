import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import api from "../api/client";
import { User } from "../types";
import { useAuth } from "../context/AuthContext";

interface CaseForm {
  title: string;
  description: string;
  cybercrime_category: string;
  incident_date: string;
  suspect_info: string;
  victim_info: string;
  status: string;
  lead_investigator: number;
}

export const CreateInvestigationPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [investigators, setInvestigators] = useState<User[]>([]);
  const [error, setError] = useState("");
  const {
    register,
    handleSubmit,
    formState: { isSubmitting },
  } = useForm<CaseForm>({
    defaultValues: {
      cybercrime_category: "IMAGE_FORGERY",
      status: "OPEN",
      lead_investigator: user?.id,
    },
  });

  useEffect(() => {
    api.get("/auth/investigators/").then((res) => setInvestigators(res.data)).catch(() => {});
  }, []);

  const onSubmit = async (data: CaseForm) => {
    setError("");
    try {
      await api.post("/investigations/", data);
      navigate("/investigations");
    } catch (err: any) {
      setError(JSON.stringify(err.response?.data || "Failed to create investigation."));
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Create New Investigation Case</h1>
        <p className="text-xs text-slate-400 mt-0.5">A unique forensic Case ID will be automatically generated upon creation</p>
      </div>

      {error && <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300">{error}</div>}

      <form onSubmit={handleSubmit(onSubmit)} className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-4 text-xs">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="block text-slate-300 mb-1.5 font-medium">Case Title *</label>
            <input
              {...register("title", { required: true })}
              placeholder="e.g., Altered Financial Statement Verification"
              className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white"
            />
          </div>

          <div>
            <label className="block text-slate-300 mb-1.5 font-medium">Cybercrime Category *</label>
            <select {...register("cybercrime_category")} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
              <option value="IMAGE_FORGERY">Digital Image Forgery</option>
              <option value="VIDEO_MANIPULATION">Video Manipulation / Deepfake</option>
              <option value="IDENTITY_THEFT">Identity Theft &amp; Impersonation</option>
              <option value="FINANCIAL_FRAUD">Cyber Financial Fraud</option>
              <option value="DOCUMENT_TAMPERING">Document Forgery / Tampering</option>
              <option value="DATA_BREACH">Unauthorized Access / Data Breach</option>
              <option value="CYBER_HARASSMENT">Cyber Harassment / Extortion</option>
              <option value="OTHER">Other Cybercrime</option>
            </select>
          </div>

          <div>
            <label className="block text-slate-300 mb-1.5 font-medium">Incident Date *</label>
            <input
              type="date"
              {...register("incident_date", { required: true })}
              className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white"
            />
          </div>

          <div>
            <label className="block text-slate-300 mb-1.5 font-medium">Initial Status</label>
            <select {...register("status")} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
              <option value="OPEN">Open</option>
              <option value="IN_PROGRESS">In Progress</option>
              <option value="UNDER_REVIEW">Under Review</option>
            </select>
          </div>

          <div>
            <label className="block text-slate-300 mb-1.5 font-medium">Lead Investigator</label>
            <select {...register("lead_investigator")} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
              {investigators.map((inv) => (
                <option key={inv.id} value={inv.id}>
                  {inv.full_name} ({inv.role})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-slate-300 mb-1.5 font-medium">Suspect Information</label>
            <textarea
              {...register("suspect_info")}
              rows={2}
              placeholder="Known aliases, IP addresses, or device details..."
              className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white"
            />
          </div>

          <div>
            <label className="block text-slate-300 mb-1.5 font-medium">Victim Information</label>
            <textarea
              {...register("victim_info")}
              rows={2}
              placeholder="Complainant or affected organization details..."
              className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white"
            />
          </div>

          <div className="sm:col-span-2">
            <label className="block text-slate-300 mb-1.5 font-medium">Case Description *</label>
            <textarea
              {...register("description", { required: true })}
              rows={4}
              placeholder="Detailed summary of the cybercrime incident and forensic objectives..."
              className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2 text-white"
            />
          </div>
        </div>

        <div className="flex justify-end gap-3 pt-2">
          <button type="button" onClick={() => navigate("/investigations")} className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300">
            Cancel
          </button>
          <button
            type="submit"
            disabled={isSubmitting}
            className="px-5 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-semibold"
          >
            {isSubmitting ? "Creating Case..." : "Create Investigation"}
          </button>
        </div>
      </form>
    </div>
  );
};
