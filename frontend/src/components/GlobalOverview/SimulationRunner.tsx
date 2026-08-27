"use client";

import React, { useState } from "react";
import { Cpu, Play, RefreshCw, Zap, CheckCircle2, Clock } from "lucide-react";
import { runCustomSimulations } from "@/lib/api";
import { SimulationMeta } from "@/types";

interface SimulationRunnerProps {
  currentMeta?: SimulationMeta;
  onSimulationComplete: (data: any) => void;
}

export function SimulationRunner({
  currentMeta,
  onSimulationComplete,
}: SimulationRunnerProps) {
  const [numSims, setNumSims] = useState<number>(10_000);
  const [isRunning, setIsRunning] = useState(false);
  const [executionTime, setExecutionTime] = useState<number | null>(null);

  const handleRun = async () => {
    setIsRunning(true);
    const start = performance.now();
    try {
      const data = await runCustomSimulations(numSims);
      const elapsed = (performance.now() - start) / 1000;
      setExecutionTime(elapsed);
      onSimulationComplete(data);
    } catch (err) {
      console.error("Simulation run error:", err);
    } finally {
      setIsRunning(false);
    }
  };

  const throughput = currentMeta
    ? Math.round(
        currentMeta.valid_simulations /
          (currentMeta.total_time_seconds || 0.001)
      )
    : 0;

  return (
    <div className="glass-panel rounded-2xl p-5 border border-slate-800 shadow-xl">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        {/* Left Info */}
        <div>
          <div className="flex items-center gap-2">
            <Cpu className="w-5 h-5 text-cyan-400" />
            <h3 className="font-bold text-sm text-white">
              Parallel Monte Carlo Engine Controller
            </h3>
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-cyan-500/10 text-cyan-300 border border-cyan-500/30 font-semibold">
              Multi-Core Python Engine
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Dispatch valid draw simulations across all available CPU worker cores in parallel.
          </p>
        </div>

        {/* Controls & Runner */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Preset Buttons */}
          <div className="flex items-center bg-slate-900/90 p-1 rounded-xl border border-slate-800">
            {[1_000, 5_000, 10_000, 25_000].map((count) => (
              <button
                key={count}
                disabled={isRunning}
                onClick={() => setNumSims(count)}
                className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                  numSims === count
                    ? "bg-gradient-to-r from-blue-600 to-cyan-600 text-white shadow-md shadow-blue-500/20"
                    : "text-slate-400 hover:text-slate-200"
                }`}
              >
                {(count / 1000).toFixed(0)}K
              </button>
            ))}
          </div>

          {/* Run Button */}
          <button
            onClick={handleRun}
            disabled={isRunning}
            className={`flex items-center gap-2 px-5 py-2 rounded-xl text-xs font-extrabold text-white shadow-lg transition-all ${
              isRunning
                ? "bg-slate-700 cursor-not-allowed opacity-75"
                : "bg-gradient-to-r from-cyan-500 via-blue-600 to-indigo-600 hover:from-cyan-400 hover:to-indigo-500 shadow-cyan-500/25 ring-1 ring-white/20 active:scale-95"
            }`}
          >
            {isRunning ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin text-cyan-200" />
                <span>Simulating {numSims.toLocaleString()} Draws...</span>
              </>
            ) : (
              <>
                <Zap className="w-4 h-4 text-amber-300 fill-amber-300" />
                <span>Run {numSims.toLocaleString()} Simulations</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Meta Stats bar */}
      {currentMeta && (
        <div className="mt-4 pt-3 border-t border-slate-800/80 grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div className="bg-slate-900/60 p-2.5 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-400">
              Valid Draws
            </span>
            <div className="text-sm font-bold text-slate-100 font-mono mt-0.5">
              {currentMeta.valid_simulations.toLocaleString()}
            </div>
          </div>

          <div className="bg-slate-900/60 p-2.5 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-400">
              Compute Time
            </span>
            <div className="text-sm font-bold text-cyan-300 font-mono mt-0.5 flex items-center gap-1">
              <Clock className="w-3.5 h-3.5" />
              <span>{currentMeta.total_time_seconds.toFixed(2)}s</span>
            </div>
          </div>

          <div className="bg-slate-900/60 p-2.5 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-400">
              Throughput
            </span>
            <div className="text-sm font-bold text-emerald-400 font-mono mt-0.5">
              {throughput.toLocaleString()} draws/s
            </div>
          </div>

          <div className="bg-slate-900/60 p-2.5 rounded-xl border border-slate-800">
            <span className="text-[10px] uppercase font-bold text-slate-400">
              Draw Validation
            </span>
            <div className="text-sm font-bold text-slate-200 font-mono mt-0.5 flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              <span>100% Legal</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
