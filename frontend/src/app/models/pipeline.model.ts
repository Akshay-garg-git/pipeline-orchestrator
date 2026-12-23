export interface PipelineTask {
  id?: number;
  name: string;
  task_type: string;
  config: Record<string, any>;
  dependencies: string[];
}

export interface Pipeline {
  id?: number;
  name: string;
  description: string;
  tasks: PipelineTask[];
}

export interface ExecutionTask {
  id: number;
  task_id: number;
  status: string;
  started_at: string | null;
  completed_at: string | null;
  duration_ms: number;
  output: string | null;
  error: string | null;
}

export interface Execution {
  id: number;
  pipeline_id: number;
  status: string;
  started_at: string | null;
  completed_at: string | null;
  tasks: ExecutionTask[];
}
