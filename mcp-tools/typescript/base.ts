export interface MCPTool {
  name: string;
  description: string;
  execute(params: Record<string, any>): Promise<Record<string, any>>;
  getSchema(): Record<string, any>;
  validateParams(params: Record<string, any>): boolean;
}

export abstract class BaseMCPTool implements MCPTool {
  constructor(
    public readonly name: string,
    public readonly description: string
  ) {}

  abstract execute(params: Record<string, any>): Promise<Record<string, any>>;
  abstract getSchema(): Record<string, any>;
  
  validateParams(params: Record<string, any>): boolean {
    // Implementation will be added
    return true;
  }
}