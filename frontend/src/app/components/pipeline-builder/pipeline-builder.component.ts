import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';

import { PipelineService } from '../../services/pipeline.service';
import { Pipeline, PipelineTask } from '../../models/pipeline.model';

@Component({
  selector: 'app-pipeline-builder',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './pipeline-builder.component.html',
  styleUrl: './pipeline-builder.component.scss'
})
export class PipelineBuilderComponent {

  name = '';
  description = '';
  aiPrompt = '';

  tasks: PipelineTask[] = [];

  loading = false;
  error = '';

  constructor(
    private pipelineService: PipelineService,
    private router: Router
  ) {}

  addTask(): void {
    this.tasks.push({
      name: '',
      task_type: 'demo',
      config: { delay: 2 },
      dependencies: []
    });
  }

  removeTask(index: number): void {
    this.tasks.splice(index, 1);

    // Remove deleted task references.
    const names = new Set(
      this.tasks.map(task => task.name)
    );

    this.tasks.forEach(task => {
      task.dependencies = task.dependencies.filter(
        dependency => names.has(dependency)
      );
    });
  }

  toggleDependency(
    task: PipelineTask,
    dependency: string,
    checked: boolean
  ): void {

    if (checked) {
      if (!task.dependencies.includes(dependency)) {
        task.dependencies.push(dependency);
      }
    } else {
      task.dependencies = task.dependencies.filter(
        item => item !== dependency
      );
    }
  }

  generateWithAI(): void {

    if (!this.aiPrompt.trim()) {
      this.error = 'Enter a pipeline description';
      return;
    }

    this.loading = true;
    this.error = '';

    this.pipelineService.generateWithAI(
      this.aiPrompt
    ).subscribe({
      next: pipeline => {
        this.name = pipeline.name;
        this.description = pipeline.description;
        this.tasks = pipeline.tasks;
        this.loading = false;
      },
      error: err => {
        this.error =
          err.error?.detail || 'AI generation failed';
        this.loading = false;
      }
    });
  }

  savePipeline(): void {

    this.error = '';

    if (!this.name.trim() || !this.tasks.length) {
      this.error = 'Name and at least one task are required';
      return;
    }

    const payload: Pipeline = {
      name: this.name,
      description: this.description,
      tasks: this.tasks
    };

    this.loading = true;

    this.pipelineService.createPipeline(payload).subscribe({
      next: () => {
        this.loading = false;
        this.router.navigate(['/']);
      },
      error: err => {
        this.error =
          err.error?.detail || 'Unable to save pipeline';
        this.loading = false;
      }
    });
  }

  getDependencyOptions(task: PipelineTask): string[] {
    return this.tasks
      .filter(item => item !== task && item.name.trim())
      .map(item => item.name);
  }
}
