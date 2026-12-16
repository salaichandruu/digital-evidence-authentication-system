import React from "react";

export const StatusBadge: React.FC<{ status: string }> = ({ status }) => {
  const normalized = (status || "").toUpperCase();
  let cls = "bg-slate-800 text-slate-300 border-slate-700";

  if (["INTEGRITY_VERIFIED", "AUTHENTIC", "CLOSED", "TRAINED", "INFO"].includes(normalized)) {
    cls = "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
  } else if (["INTEGRITY_MISMATCH", "POTENTIALLY_MANIPULATED", "CRITICAL", "TRUE"].includes(normalized)) {
    cls = "bg-rose-500/15 text-rose-300 border-rose-500/30";
  } else if (["IN_PROGRESS", "UNDER_REVIEW", "WARNING", "OPEN"].includes(normalized)) {
    cls = "bg-amber-500/15 text-amber-300 border-amber-500/30";
  } else if (["MODEL_NOT_TRAINED", "PENDING"].includes(normalized)) {
    cls = "bg-blue-500/15 text-blue-300 border-blue-500/30";
  }

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${cls}`}>
      {status.replace(/_/g, " ")}
    </span>
  );
};
