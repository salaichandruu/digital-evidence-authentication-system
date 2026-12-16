import React, { useEffect, useState } from "react";
import { Cpu } from "lucide-react";
import api from "../api/client";
import { ELAResult, EvidenceFile } from "../types";
import { AuthEvidenceImage } from "../components/AuthEvidenceImage";

export const ELAVisualizationPage: React.FC = () => {
  const [images, setImages] = useState<EvidenceFile[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [quality, setQuality] = useState(90);
  const [running, setRunning] = useState(false);
  const [ela, setEla] = useState<ELAResult | null>(null);

  useEffect(() => {
    api.get("/evidence/?file_category=IMAGE").then((res) => {
      const list = res.data.results ?? res.data;
      setImages(list);
      if (list.length > 0) setSelectedId(String(list[0].id));
    });
    api.get("/forensics/ela/history/").then((res) => {
      const list = res.data.results ?? res.data;
      if (list.length > 0) setEla(list[0]);
    });
  }, []);

  const runELA = async () => {
    if (!selectedId) return;
    setRunning(true);
    try {
      const res = await api.post("/forensics/ela/", { evidence_id: Number(selectedId), quality });
      setEla(res.data);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Error Level Analysis (ELA) Visualization</h1>
        <p className="text-xs text-slate-400 mt-0.5">Detects compression-level inconsistencies across JPEG/image regions</p>
      </div>

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-5 flex flex-wrap gap-4 items-end text-xs">
        <div className="flex-1 min-w-[240px]">
          <label className="block text-slate-300 mb-1.5 font-medium">Image Evidence</label>
          <select value={selectedId} onChange={(e) => setSelectedId(e.target.value)} className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white">
            {images.map((i) => <option key={i.id} value={i.id}>{i.evidence_id} — {i.original_filename}</option>)}
          </select>
        </div>
        <div className="w-40">
          <label className="block text-slate-300 mb-1.5 font-medium">JPEG Quality: {quality}%</label>
          <input type="range" min={50} max={98} value={quality} onChange={(e) => setQuality(Number(e.target.value))} className="w-full" />
        </div>
        <button onClick={runELA} disabled={running || !selectedId} className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg inline-flex items-center gap-2">
          <Cpu className="h-4 w-4" /> {running ? "Generating ELA..." : "Generate ELA"}
        </button>
      </div>

      {ela && (
        <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-5">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <div className="text-xs text-slate-400 mb-2">Original Evidence Image</div>
              <AuthEvidenceImage evidenceId={ela.evidence} alt="Original" className="w-full h-72 object-contain bg-[#070B14] rounded-lg border border-slate-800" />
            </div>
            <div>
              <div className="text-xs text-slate-400 mb-2">ELA Heatmap Output (Q={ela.quality_level})</div>
              <img src={ela.ela_image_url} alt="ELA Output" className="w-full h-72 object-contain bg-[#070B14] rounded-lg border border-slate-800" />
            </div>
          </div>

          <div className="p-4 rounded-lg bg-[#070B14] border border-slate-800 text-xs space-y-2">
            <div className="flex flex-wrap gap-6 text-slate-200 font-mono">
              <span>Mean Error: {ela.mean_error}</span>
              <span>Std Error: {ela.std_error}</span>
              <span>Max Error: {ela.max_error}</span>
            </div>
            <p className="text-slate-300">{ela.observations}</p>
          </div>

          {ela.high_variance_regions.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold text-amber-300 mb-2">Suspicious High-Variance Grid Regions</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
                {ela.high_variance_regions.map((r, idx) => (
                  <div key={idx} className="bg-[#070B14] border border-amber-500/30 p-3 rounded-lg">
                    <div className="font-mono text-amber-300 font-semibold">{r.region}</div>
                    <div className="text-slate-400 mt-1">Box: ({r.x}, {r.y}) {r.width}x{r.height}</div>
                    <div className="text-white mt-0.5">Mean Error: {r.mean_error}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
