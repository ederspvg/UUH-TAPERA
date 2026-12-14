export const CG999GuardPlugin = async () => {
  return {
    "tool.execute.before": async (input, output) => {
      const fp = String(output?.args?.filePath || output?.args?.path || "");
      if (input.tool === "read" && fp.toLowerCase().includes(".env")) {
        throw new Error("CG999 Guard: leitura de arquivos .env bloqueada por segurança.");
      }
    },
  };
};
