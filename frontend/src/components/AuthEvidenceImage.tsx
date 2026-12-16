import React, { useEffect, useState } from "react";
import api from "../api/client";

interface AuthImageProps {
  evidenceId: number;
  alt: string;
  className?: string;
}

export const AuthEvidenceImage: React.FC<AuthImageProps> = ({ evidenceId, alt, className = "" }) => {
  const [src, setSrc] = useState<string>("");
  const [error, setError] = useState<boolean>(false);

  useEffect(() => {
    let url = "";
    let active = true;
    setError(false);
    api
      .get(`/evidence/${evidenceId}/preview/`, { responseType: "blob" })
      .then((res) => {
        if (!active) return;
        url = URL.createObjectURL(res.data);
        setSrc(url);
      })
      .catch(() => {
        if (active) setError(true);
      });

    return () => {
      active = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, [evidenceId]);

  if (error) {
    return <div className={`bg-slate-900 border border-slate-800 flex items-center justify-center text-xs text-slate-500 ${className}`}>Preview unavailable</div>;
  }
  if (!src) {
    return <div className={`bg-slate-900/60 animate-pulse ${className}`} />;
  }
  return <img src={src} alt={alt} className={className} />;
};
