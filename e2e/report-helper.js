import fs from "node:fs";
import path from "node:path";
import test from "node:test";

export function createSuiteRecorder(suiteName, outputJsonPath) {
  const results = [];
  let counter = 0;

  function tc(name, moduleName, fn) {
    const idx = ++counter;
    const testId = `TC-${String(idx).padStart(3, "0")}`;
    return test(`${testId} | ${name}`, async (t) => {
      const start = performance.now();
      try {
        await fn(t);
        const duration = Number(((performance.now() - start) / 1000).toFixed(4));
        results.push({
          test_id: testId,
          name,
          module: moduleName,
          status: "Passed",
          duration,
          details: "Assertion passed",
        });
      } catch (err) {
        const duration = Number(((performance.now() - start) / 1000).toFixed(4));
        results.push({
          test_id: testId,
          name,
          module: moduleName,
          status: "Failed",
          duration,
          details: err?.stack || err?.message || String(err),
        });
        throw err;
      }
    });
  }

  function flush() {
    const outPath = path.resolve(outputJsonPath);
    fs.mkdirSync(path.dirname(outPath), { recursive: true });
    fs.writeFileSync(outPath, JSON.stringify({ suite_name: suiteName, results }, null, 2), "utf-8");
    console.log(`Saved ${results.length} test results for ${suiteName} to ${outPath}`);
  }

  return { tc, flush };
}
