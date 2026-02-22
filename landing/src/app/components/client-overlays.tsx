'use client';

import dynamic from "next/dynamic";

const MetricsDashboard = dynamic(() => import("./metrics-dashboard").then(m => ({ default: m.MetricsDashboard })), {
  ssr: false,
});

const LiveActivity = dynamic(() => import("./live-activity").then(m => ({ default: m.LiveActivity })), {
  ssr: false,
});

export function ClientOverlays() {
  return (
    <>
      <MetricsDashboard />
      <LiveActivity />
    </>
  );
}
