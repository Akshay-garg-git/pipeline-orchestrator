import {
  Component,
  OnDestroy,
  OnInit
} from '@angular/core';

import { CommonModule } from '@angular/common';
import { ActivatedRoute } from '@angular/router';

import { ExecutionService } from '../../services/execution.service';
import { Execution } from '../../models/pipeline.model';

@Component({
  selector: 'app-execution-detail',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './execution-detail.component.html',
  styleUrl: './execution-detail.component.scss'
})
export class ExecutionDetailComponent
  implements OnInit, OnDestroy {

  execution?: Execution;
  eventSource?: EventSource;

  executionId = 0;

  constructor(
    private route: ActivatedRoute,
    private executionService: ExecutionService
  ) {}

  ngOnInit(): void {

    this.executionId = Number(
      this.route.snapshot.paramMap.get('id')
    );

    this.loadExecution();

    this.eventSource =
      this.executionService.connectToExecution(
        this.executionId,
        data => {
          this.execution = data;
        }
      );
  }

  loadExecution(): void {

    this.executionService.getExecution(
      this.executionId
    ).subscribe({
      next: data => this.execution = data
    });
  }

  getStatusClass(status: string): string {
    return status.toLowerCase();
  }

  ngOnDestroy(): void {
    this.eventSource?.close();
  }
}
