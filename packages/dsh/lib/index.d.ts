export declare const name = 'dsh-visual-studio';
export declare const inject: readonly ['tools'];
export interface PluginConfig {
  pythonPath?: string;
  timeoutMs?: number;
}
export declare function apply(ctx: { tools: { register: (tool: unknown) => void } }, config?: PluginConfig): void;
