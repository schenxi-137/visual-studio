export declare const name = 'dsh-visual-studio';
export declare const inject: readonly ['tools', 'skills'];
export interface PluginConfig {
  pythonPath?: string;
  timeoutMs?: number;
  tools?: boolean;
  skill?: boolean;
  rank?: number;
  providerName?: string;
}
export declare function apply(
  ctx: {
    tools?: { register: (tool: Record<string, unknown>) => void };
    skills?: { registerProvider: (factory: () => unknown) => void };
  },
  config?: PluginConfig
): void;
