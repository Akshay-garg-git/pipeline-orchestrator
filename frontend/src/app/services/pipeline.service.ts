import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { Pipeline } from '../models/pipeline.model';

@Injectable({
  providedIn: 'root'
})
export class PipelineService {

  private api = 'http://localhost:8000/api';

  constructor(private http: HttpClient) {}

  getPipelines(): Observable<any[]> {
    return this.http.get<any[]>(
      `${this.api}/pipelines`
    );
  }

  getPipeline(id: number): Observable<Pipeline> {
    return this.http.get<Pipeline>(
      `${this.api}/pipelines/${id}`
    );
  }

  createPipeline(pipeline: Pipeline): Observable<any> {
    return this.http.post(
      `${this.api}/pipelines`,
      pipeline
    );
  }

  generateWithAI(description: string): Observable<Pipeline> {
    return this.http.post<Pipeline>(
      `${this.api}/pipelines/generate-with-ai`,
      { description }
    );
  }

  deletePipeline(id: number): Observable<any> {
    return this.http.delete(
      `${this.api}/pipelines/${id}`
    );
  }
}
