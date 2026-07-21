import { Hono } from 'hono';
import { serve } from '@hono/node-server';
import { serveStatic } from '@hono/node-server/serve-static';
import { GrpcRouterClient } from './grpc-client';

const app = new Hono();

// Targets configuration
const CONFIG = {
  restFp32: 'http://localhost:8002/predict',
  restInt8: 'http://localhost:8003/predict',
  grpcFp32: 'localhost:50052',
  grpcInt8: 'localhost:50053',
};

// Initialize gRPC clients
const grpcClients = {
  fp32: new GrpcRouterClient(CONFIG.grpcFp32),
  int8: new GrpcRouterClient(CONFIG.grpcInt8),
};

// 1. Predict API endpoint
app.post('/api/predict', async (c) => {
  try {
    const body = await c.req.json();
    const text = body.text || '';
    const protocol = body.protocol || 'rest'; // 'rest' | 'grpc'
    const engine = body.engine || 'onnx_fp32'; // 'onnx_fp32' | 'onnx_int8'

    if (!text.trim()) {
      return c.json({ error: 'Text cannot be empty' }, 400);
    }

    const tStart = performance.now();
    let result: any;
    let backendLatency = 0;

    if (protocol === 'rest') {
      const url = engine === 'onnx_int8' ? CONFIG.restInt8 : CONFIG.restFp32;
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      if (!res.ok) {
        throw new Error(`REST backend returned status ${res.status}`);
      }
      result = await res.json();
      backendLatency = result.inference_ms || 0;
    } else {
      const client = engine === 'onnx_int8' ? grpcClients.int8 : grpcClients.fp32;
      result = await client.predict(text);
      backendLatency = result.inference_ms || 0;
    }

    const totalDuration = performance.now() - tStart;

    return c.json({
      success: true,
      protocol,
      engine,
      total_latency_ms: totalDuration,
      backend_latency_ms: backendLatency,
      data: result,
    });
  } catch (error: any) {
    return c.json({ success: false, error: error.message }, 500);
  }
});

// Helper for benchmark runs
async function executeRequest(config: { protocol: string; engine: string }, text: string): Promise<{ success: boolean; latency: number }> {
  const t0 = performance.now();
  try {
    if (config.protocol === 'rest') {
      const url = config.engine === 'onnx_int8' ? CONFIG.restInt8 : CONFIG.restFp32;
      const res = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      });
      if (res.status === 200) {
        await res.json();
        return { success: true, latency: performance.now() - t0 };
      }
    } else {
      const client = config.engine === 'onnx_int8' ? grpcClients.int8 : grpcClients.fp32;
      await client.predict(text);
      return { success: true, latency: performance.now() - t0 };
    }
  } catch (e) {
    // Catch error
  }
  return { success: false, latency: performance.now() - t0 };
}

// 2. Benchmarking API endpoint
app.get('/api/benchmark', async (c) => {
  const numRequests = parseInt(c.req.query('requests') || '50', 10);
  const concurrency = parseInt(c.req.query('concurrency') || '5', 10);
  const benchmarkPrompt = 'hitung 12 persen dari 1500 dong untuk demo performa router ini';

  const targets = [
    { name: 'REST FP32', protocol: 'rest', engine: 'onnx_fp32' },
    { name: 'REST INT8', protocol: 'rest', engine: 'onnx_int8' },
    { name: 'gRPC FP32', protocol: 'grpc', engine: 'onnx_fp32' },
    { name: 'gRPC INT8', protocol: 'grpc', engine: 'onnx_int8' },
  ];

  const reports: any[] = [];

  for (const target of targets) {
    const latencies: number[] = [];
    let errors = 0;
    const tStartSuite = performance.now();

    // Chunking concurrent requests
    for (let i = 0; i < numRequests; i += concurrency) {
      const chunk = Array.from({ length: Math.min(concurrency, numRequests - i) }, () =>
        executeRequest({ protocol: target.protocol, engine: target.engine }, benchmarkPrompt)
      );
      const results = await Promise.all(chunk);
      for (const res of results) {
        latencies.push(res.latency);
        if (!res.success) {
          errors++;
        }
      }
    }

    const suiteDuration = (performance.now() - tStartSuite) / 1000.0;
    latencies.sort((a, b) => a - b);

    const p50 = latencies[Math.floor(latencies.length * 0.50)] || 0;
    const p90 = latencies[Math.floor(latencies.length * 0.90)] || 0;
    const p95 = latencies[Math.floor(latencies.length * 0.95)] || 0;
    const p99 = latencies[Math.floor(latencies.length * 0.99)] || 0;
    const avg = latencies.reduce((acc, v) => acc + v, 0) / (latencies.length || 1);
    const rps = latencies.length / suiteDuration;

    reports.push({
      target: target.name,
      protocol: target.protocol.toUpperCase(),
      engine: target.engine.replace('onnx_', '').toUpperCase(),
      rps: parseFloat(rps.toFixed(1)),
      avg_latency_ms: parseFloat(avg.toFixed(2)),
      p50_latency_ms: parseFloat(p50.toFixed(2)),
      p95_latency_ms: parseFloat(p95.toFixed(2)),
      p99_latency_ms: parseFloat(p99.toFixed(2)),
      error_rate: parseFloat(((errors / numRequests) * 100).toFixed(2)),
    });
  }

  return c.json({
    success: true,
    requests_evaluated: numRequests,
    concurrency,
    results: reports,
  });
});

// Serve static frontend
app.use('/*', serveStatic({ root: './public' }));

const port = 3000;
console.log(`🚀 Gateway server running at http://localhost:${port}`);
serve({ fetch: app.fetch, port });
