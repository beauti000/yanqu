// 类型定义

export interface Project {
    id: number;
    name: string;
    description?: string;
    created_at: string;
    updated_at: string;
}

export interface Document {
    id: number;
    project_id: number;
    filename: string;
    file_type: string;
    file_size: number;
    status: 'pending' | 'analyzing' | 'analyzed' | 'generating' | 'completed' | 'error';
    analysis_result?: AnalysisResult;
    created_at: string;
    updated_at: string;
}

export interface AnalysisResult {
    features: Feature[];
    business_rules: string[];
    edge_cases: string[];
    exception_scenarios: string[];
    user_flows: string[];
    data_requirements: string[];
}

export interface Feature {
    name: string;
    description: string;
    type: string;
}

export interface TestCase {
    id: number;
    tc_id?: string;
    name: string;
    priority: 'P0' | 'P1' | 'P2';
    test_type: string;
    precondition?: string;
    steps: string;
    expected_result: string;
    actual_result?: string;
    status: 'draft' | 'ready' | 'passed' | 'failed' | 'blocked';
    remarks?: string;
    document_id: number;
    project_id: number;
    created_at: string;
    updated_at: string;
}

export interface TestCaseStatistics {
    project_id: number;
    total: number;
    by_priority: Record<string, number>;
    by_test_type: Record<string, number>;
    by_status: Record<string, number>;
}

export type ViewType = 'projects' | 'documents' | 'testcases';

export interface Toast {
    id: string;
    message: string;
    type: 'success' | 'error' | 'info';
}
