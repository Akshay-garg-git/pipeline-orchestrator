import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';

import { PipelineService } from '../../services/pipeline.service';
import { ExecutionService } from '../../services/execution.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.scss'
})
export class DashboardComponent implements OnInit {

  pipelines: any[] = [];
  executions: any[] = [];

  loading = false;
  message = '';

  constructor(
    private pipelineService: PipelineService,
    private executionService: ExecutionService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.loadData();
  }

  loadData(): void {
    this.loading = true;

    this.pipelineService.getPipelines().subscribe({
      next: data => {
        this.pipelines = data;
        this.loading = false;
      },
      error: () => {
        this.message = 'Unable to load pipelines';
        this.loading = false;
      }
    });

    this.executionService.getExecutions().subscribe({
      next: data => this.executions = data
    });
  }

  runPipeline(id: number): void {

    this.executionService.startExecution(id).subscribe({
      next: response => {
        this.router.navigate([
          '/execution',
          response.execution_id
        ]);
      },
      error: error => {
        this.message =
          error.error?.detail || 'Execution failed to start';
      }
    });
  }

  createPipeline(): void {
    this.router.navigate(['/create']);
  }
}
