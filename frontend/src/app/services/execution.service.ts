import { Injectable, NgZone } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { Execution } from '../models/pipeline.model';

@Injectable({
  providedIn: 'root'
})
export class ExecutionService {

  private api = 'http://localhost:8000/api';

  constructor(
    private http: HttpClient,
    private zone: NgZone
  ) {}

  startExecution(pipelineId: number): Observable<any> {
    return this.http.post(
      `${this.api}/executions/pipeline/${pipelineId}`,
      {}
    );
  }

  getExecution(id: number): Observable<Execution> {
    return this.http.get<Execution>(
      `${this.api}/executions/${id}`
    );
  }

  getExecutions(): Observable<any[]> {
    return this.http.get<any[]>(
      `${this.api}/executions`
    );
  }

  connectToExecution(
    executionId: number,
    onUpdate: (data: Execution) => void
  ): EventSource {

    const source = new EventSource(
      `${this.api}/events/${executionId}`
    );

    source.onmessage = event => {
      this.zone.run(() => {
        onUpdate(JSON.parse(event.data));
      });
    };

    source.onerror = error => {
      console.error('SSE connection error', error);
    };

    return source;
  }
}
