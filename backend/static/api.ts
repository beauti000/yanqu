// API客户端

const API_BASE_URL = 'http://localhost:8000/api';

// 创建axios实例
const api = axios.create({
    baseURL: API_BASE_URL,
    timeout: 30000,
    headers: {
        'Content-Type': 'application/json'
    }
});

// 请求拦截器
api.interceptors.request.use(
    (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// 响应拦截器
api.interceptors.response.use(
    (response) => {
        return response;
    },
    (error) => {
        console.error('API Error:', error);
        const message = error.response?.data?.detail || error.message || '请求失败';
        return Promise.reject(new Error(message));
    }
);

// 项目API
export const projectApi = {
    // 获取所有项目
    getAll: () => api.get('/projects/'),
    
    // 创建项目
    create: (data: { name: string; description?: string }) => 
        api.post('/projects/', data),
    
    // 获取项目详情
    getById: (id: number) => api.get(`/projects/${id}`),
    
    // 删除项目
    delete: (id: number) => api.delete(`/projects/${id}`)
};

// 文档API
export const documentApi = {
    // 上传文档
    upload: (projectId: number, file: File, onProgress?: (progress: number) => void) => {
        const formData = new FormData();
        formData.append('file', file);
        
        return api.post(`/documents/upload/${projectId}`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            },
            onUploadProgress: (progressEvent) => {
                if (onProgress && progressEvent.total) {
                    const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                    onProgress(progress);
                }
            }
        });
    },
    
    // 获取项目下的所有文档
    getByProject: (projectId: number) => api.get(`/documents/project/${projectId}`),
    
    // 获取文档详情
    getById: (id: number) => api.get(`/documents/${id}`),
    
    // 分析文档
    analyze: (id: number) => api.post(`/documents/${id}/analyze`),
    
    // 生成测试用例
    generate: (id: number) => api.post(`/documents/${id}/generate`),
    
    // 删除文档
    delete: (id: number) => api.delete(`/documents/${id}`)
};

// 测试用例API
export const testcaseApi = {
    // 获取项目下的所有测试用例
    getByProject: (projectId: number, params?: { 
        priority?: string; 
        test_type?: string; 
        status?: string;
        skip?: number;
        limit?: number;
    }) => api.get(`/testcases/project/${projectId}`, { params }),
    
    // 获取测试用例详情
    getById: (id: number) => api.get(`/testcases/${id}`),
    
    // 更新测试用例
    update: (id: number, data: Partial<TestCase>) => api.put(`/testcases/${id}`, data),
    
    // 删除测试用例
    delete: (id: number) => api.delete(`/testcases/${id}`),
    
    // 获取统计信息
    getStatistics: (projectId: number) => api.get(`/testcases/statistics/${projectId}`)
};

// 导出API
export const exportApi = {
    // 导出Excel
    exportExcel: (projectId: number) => 
        api.post(`/export/project/${projectId}/excel`, {}, { responseType: 'blob' }),
    
    // 导出JSON
    exportJson: (projectId: number) => 
        api.post(`/export/project/${projectId}/json`, {}, { responseType: 'blob' }),
    
    // 导出HTML
    exportHtml: (projectId: number) => 
        api.get(`/export/project/${projectId}/html`, { responseType: 'blob' })
};

// 健康检查
export const healthCheck = () => axios.get('http://localhost:8000/health');

export default api;
