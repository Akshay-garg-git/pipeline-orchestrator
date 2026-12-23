import { Routes } from '@angular/router';

import { DashboardComponent } from
  './components/dashboard/dashboard.component';

import { PipelineBuilderComponent } from
  './components/pipeline-builder/pipeline-builder.component';

import { ExecutionDetailComponent } from
  './components/execution-detail/execution-detail.component';

export const routes: Routes = [
  {
    path: '',
    component: DashboardComponent
  },
  {
    path: 'create',
    component: PipelineBuilderComponent
  },
  {
    path: 'execution/:id',
    component: ExecutionDetailComponent
  },
  {
    path: '**',
    redirectTo: ''
  }
];
