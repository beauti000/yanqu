// 主应用组件

const { useState, useEffect, useCallback } = React;

// API配置
const API_BASE_URL = 'http://localhost:8000/api';

// API客户端
const api = axios.create({
    baseURL: API_BASE_URL,
    timeout: 30000,
    headers: {
        'Content-Type': 'application/json'
    }
});

// 工具函数
const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

const formatDate = (dateStr: string): string => {
    const date = new Date(dateStr);
    return date.toLocaleString('zh-CN');
};

// Toast组件
const ToastContainer = ({ toasts, onRemove }) => {
    useEffect(() => {
        toasts.forEach(toast => {
            setTimeout(() => onRemove(toast.id), 3000);
        });
    }, [toasts, onRemove]);

    return (
        <>
            {toasts.map(toast => (
                <div key={toast.id} className={`toast toast-${toast.type}`}>
                    {toast.message}
                </div>
            ))}
        </>
    );
};

// 加载组件
const LoadingOverlay = ({ message = '加载中...' }) => (
    <div className="loading-overlay">
        <div className="loading"></div>
        <div className="loading-text">{message}</div>
    </div>
);

// 空状态组件
const EmptyState = ({ icon, title, description }) => (
    <div className="empty-state">
        <div className="empty-state-icon">{icon}</div>
        <div className="empty-state-title">{title}</div>
        {description && <div>{description}</div>}
    </div>
);

// 模态框组件
const Modal = ({ title, onClose, children, footer }) => (
    <div className="modal-overlay" onClick={onClose}>
        <div className="modal" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
                <div className="modal-title">{title}</div>
                <button className="modal-close" onClick={onClose}>&times;</button>
            </div>
            <div className="modal-body">{children}</div>
            {footer && <div className="modal-footer">{footer}</div>}
        </div>
    </div>
);

// 项目管理组件
const ProjectManager: React.FC<{
    onSelectProject: (project: Project) => void;
    onShowToast: (message: string, type: Toast['type']) => void;
}> = ({ onSelectProject, onShowToast }) => {
    const [projects, setProjects] = useState<Project[]>([]);
    const [loading, setLoading] = useState(false);
    const [showCreateModal, setShowCreateModal] = useState(false);
    const [newProject, setNewProject] = useState({ name: '', description: '' });

    const fetchProjects = useCallback(async () => {
        setLoading(true);
        try {
            const response = await api.get('/projects/');
            setProjects(response.data);
        } catch (error: any) {
            onShowToast(error.message || '获取项目列表失败', 'error');
        } finally {
            setLoading(false);
        }
    }, [onShowToast]);

    useEffect(() => {
        fetchProjects();
    }, [fetchProjects]);

    const handleCreate = async () => {
        if (!newProject.name.trim()) {
            onShowToast('请输入项目名称', 'error');
            return;
        }
        try {
            await api.post('/projects/', newProject);
            onShowToast('项目创建成功', 'success');
            setShowCreateModal(false);
            setNewProject({ name: '', description: '' });
            fetchProjects();
        } catch (error: any) {
            onShowToast(error.message || '创建项目失败', 'error');
        }
    };

    const handleDelete = async (id: number) => {
        if (!confirm('确定要删除这个项目吗？这将同时删除所有关联的文档和测试用例。')) return;
        try {
            await api.delete(`/projects/${id}`);
            onShowToast('项目删除成功', 'success');
            fetchProjects();
        } catch (error: any) {
            onShowToast(error.message || '删除项目失败', 'error');
        }
    };

    return (
        <div>
            <div className="card-header">
                <div className="card-title">项目管理</div>
                <button className="btn btn-primary" onClick={() => setShowCreateModal(true)}>
                    + 创建项目
                </button>
            </div>

            {loading ? (
                <LoadingOverlay />
            ) : projects.length === 0 ? (
                <EmptyState 
                    icon="📁" 
                    title="暂无项目" 
                    description="点击上方按钮创建第一个项目" 
                />
            ) : (
                <div className="table-container">
                    <table className="table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>项目名称</th>
                                <th>描述</th>
                                <th>创建时间</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                            {projects.map(project => (
                                <tr key={project.id}>
                                    <td>{project.id}</td>
                                    <td>{project.name}</td>
                                    <td>{project.description || '-'}</td>
                                    <td>{formatDate(project.created_at)}</td>
                                    <td>
                                        <button 
                                            className="btn btn-secondary" 
                                            style={{ marginRight: 8 }}
                                            onClick={() => onSelectProject(project)}
                                        >
                                            查看
                                        </button>
                                        <button 
                                            className="btn btn-danger" 
                                            onClick={() => handleDelete(project.id)}
                                        >
                                            删除
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {showCreateModal && (
                <Modal
                    title="创建新项目"
                    onClose={() => setShowCreateModal(false)}
                    footer={
                        <>
                            <button className="btn btn-secondary" onClick={() => setShowCreateModal(false)}>
                                取消
                            </button>
                            <button className="btn btn-primary" onClick={handleCreate}>
                                创建
                            </button>
                        </>
                    }
                >
                    <div className="form-group">
                        <label className="form-label">项目名称 *</label>
                        <input
                            type="text"
                            className="form-input"
                            value={newProject.name}
                            onChange={e => setNewProject({ ...newProject, name: e.target.value })}
                            placeholder="输入项目名称"
                        />
                    </div>
                    <div className="form-group">
                        <label className="form-label">项目描述</label>
                        <textarea
                            className="form-textarea"
                            value={newProject.description}
                            onChange={e => setNewProject({ ...newProject, description: e.target.value })}
                            placeholder="输入项目描述（可选）"
                        />
                    </div>
                </Modal>
            )}
        </div>
    );
};

// 文档上传组件
const DocumentUpload: React.FC<{
    project: Project;
    onShowToast: (message: string, type: Toast['type']) => void;
}> = ({ project, onShowToast }) => {
    const [documents, setDocuments] = useState<Document[]>([]);
    const [loading, setLoading] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [dragOver, setDragOver] = useState(false);
    const [analyzingId, setAnalyzingId] = useState<number | null>(null);
    const [generatingId, setGeneratingId] = useState<number | null>(null);

    const fetchDocuments = useCallback(async () => {
        setLoading(true);
        try {
            const response = await api.get(`/documents/project/${project.id}`);
            setDocuments(response.data);
        } catch (error: any) {
            onShowToast(error.message || '获取文档列表失败', 'error');
        } finally {
            setLoading(false);
        }
    }, [project.id, onShowToast]);

    useEffect(() => {
        fetchDocuments();
    }, [fetchDocuments]);

    const handleFileSelect = async (files: FileList | null) => {
        if (!files || files.length === 0) return;
        
        const file = files[0];
        const allowedTypes = ['.docx', '.pdf', '.md', '.txt'];
        const fileExt = '.' + file.name.split('.').pop()?.toLowerCase();
        
        if (!allowedTypes.includes(fileExt)) {
            onShowToast('不支持的文件格式，请上传 .docx, .pdf, .md 或 .txt 文件', 'error');
            return;
        }

        setUploading(true);
        try {
            const formData = new FormData();
            formData.append('file', file);
            
            await api.post(`/documents/upload/${project.id}`, formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            
            onShowToast('文档上传成功', 'success');
            fetchDocuments();
        } catch (error: any) {
            onShowToast(error.message || '上传失败', 'error');
        } finally {
            setUploading(false);
        }
    };

    const handleAnalyze = async (docId: number) => {
        setAnalyzingId(docId);
        try {
            await api.post(`/documents/${docId}/analyze`);
            onShowToast('文档分析完成', 'success');
            fetchDocuments();
        } catch (error: any) {
            onShowToast(error.message || '分析失败', 'error');
        } finally {
            setAnalyzingId(null);
        }
    };

    const handleGenerate = async (docId: number) => {
        setGeneratingId(docId);
        try {
            await api.post(`/documents/${docId}/generate`);
            onShowToast('测试用例生成完成', 'success');
            fetchDocuments();
        } catch (error: any) {
            onShowToast(error.message || '生成失败', 'error');
        } finally {
            setGeneratingId(null);
        }
    };

    const handleDelete = async (docId: number) => {
        if (!confirm('确定要删除这个文档吗？')) return;
        try {
            await api.delete(`/documents/${docId}`);
            onShowToast('文档删除成功', 'success');
            fetchDocuments();
        } catch (error: any) {
            onShowToast(error.message || '删除失败', 'error');
        }
    };

    const getStatusTag = (status: string) => {
        const statusMap: Record<string, { text: string; class: string }> = {
            pending: { text: '待处理', class: 'tag-status-pending' },
            analyzing: { text: '分析中', class: 'tag-status-analyzing' },
            analyzed: { text: '已分析', class: 'tag-status-analyzed' },
            generating: { text: '生成中', class: 'tag-status-generating' },
            completed: { text: '已完成', class: 'tag-status-completed' },
            error: { text: '错误', class: 'tag-status-error' }
        };
        const statusInfo = statusMap[status] || { text: status, class: '' };
        return <span className={`tag ${statusInfo.class}`}>{statusInfo.text}</span>;
    };

    return (
        <div>
            <div className="card-header">
                <div className="card-title">文档管理 - {project.name}</div>
            </div>

            <div
                className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
                onDragOver={e => { e.preventDefault(); setDragOver(true); }}
                onDragLeave={() => setDragOver(false)}
                onDrop={e => { e.preventDefault(); setDragOver(false); handleFileSelect(e.dataTransfer.files); }}
                onClick={() => document.getElementById('file-input')?.click()}
            >
                <div className="upload-zone-icon">📄</div>
                <div className="upload-zone-text">
                    {uploading ? '上传中...' : '点击或拖拽文件到此处上传'}
                </div>
                <div className="upload-zone-hint">
                    支持格式: .docx, .pdf, .md, .txt
                </div>
                <input
                    id="file-input"
                    type="file"
                    style={{ display: 'none' }}
                    accept=".docx,.pdf,.md,.txt"
                    onChange={e => handleFileSelect(e.target.files)}
                />
            </div>

            {loading ? (
                <LoadingOverlay />
            ) : documents.length === 0 ? (
                <EmptyState 
                    icon="📂" 
                    title="暂无文档" 
                    description="请上传游戏策划文档" 
                />
            ) : (
                <div className="file-list">
                    {documents.map(doc => (
                        <div key={doc.id} className="file-item">
                            <div className="file-icon">📄</div>
                            <div className="file-info">
                                <div className="file-name">{doc.filename}</div>
                                <div className="file-size">
                                    {formatFileSize(doc.file_size)} · {formatDate(doc.created_at)}
                                </div>
                            </div>
                            <div className="file-status">
                                {getStatusTag(doc.status)}
                            </div>
                            <div style={{ marginLeft: 16 }}>
                                {doc.status === 'pending' && (
                                    <button 
                                        className="btn btn-primary" 
                                        style={{ marginRight: 8 }}
                                        onClick={() => handleAnalyze(doc.id)}
                                        disabled={analyzingId === doc.id}
                                    >
                                        {analyzingId === doc.id ? '分析中...' : '分析'}
                                    </button>
                                )}
                                {doc.status === 'analyzed' && (
                                    <button 
                                        className="btn btn-success" 
                                        style={{ marginRight: 8 }}
                                        onClick={() => handleGenerate(doc.id)}
                                        disabled={generatingId === doc.id}
                                    >
                                        {generatingId === doc.id ? '生成中...' : '生成测试用例'}
                                    </button>
                                )}
                                <button 
                                    className="btn btn-danger" 
                                    onClick={() => handleDelete(doc.id)}
                                >
                                    删除
                                </button>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

// 测试用例管理组件
const TestCaseManager: React.FC<{
    project: Project;
    onShowToast: (message: string, type: Toast['type']) => void;
}> = ({ project, onShowToast }) => {
    const [testcases, setTestcases] = useState<TestCase[]>([]);
    const [loading, setLoading] = useState(false);
    const [filters, setFilters] = useState({
        priority: '',
        test_type: '',
        status: ''
    });
    const [selectedTestCase, setSelectedTestCase] = useState<TestCase | null>(null);

    const fetchTestCases = useCallback(async () => {
        setLoading(true);
        try {
            const params: any = {};
            if (filters.priority) params.priority = filters.priority;
            if (filters.test_type) params.test_type = filters.test_type;
            if (filters.status) params.status = filters.status;
            
            const response = await api.get(`/testcases/project/${project.id}`, { params });
            setTestcases(response.data.testcases || []);
        } catch (error: any) {
            onShowToast(error.message || '获取测试用例失败', 'error');
        } finally {
            setLoading(false);
        }
    }, [project.id, filters, onShowToast]);

    useEffect(() => {
        fetchTestCases();
    }, [fetchTestCases]);

    const handleExport = async (format: 'excel' | 'json' | 'html') => {
        try {
            let response;
            let filename: string;
            let mimeType: string;
            
            switch (format) {
                case 'excel':
                    response = await api.post(`/export/project/${project.id}/excel`, {}, { responseType: 'blob' });
                    filename = `testcases_${project.id}.xlsx`;
                    mimeType = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
                    break;
                case 'json':
                    response = await api.post(`/export/project/${project.id}/json`, {}, { responseType: 'blob' });
                    filename = `testcases_${project.id}.json`;
                    mimeType = 'application/json';
                    break;
                case 'html':
                    response = await api.get(`/export/project/${project.id}/html`, { responseType: 'blob' });
                    filename = `testcases_${project.id}.html`;
                    mimeType = 'text/html';
                    break;
            }
            
            const blob = new Blob([response.data], { type: mimeType });
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = filename;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            window.URL.revokeObjectURL(url);
            
            onShowToast(`导出${format.toUpperCase()}成功`, 'success');
        } catch (error: any) {
            onShowToast(error.message || '导出失败', 'error');
        }
    };

    const getPriorityTag = (priority: string) => {
        return <span className={`tag tag-${priority.toLowerCase()}`}>{priority}</span>;
    };

    const testTypes = [
        '功能测试', '边界测试', '异常测试', '性能测试', 'UI测试',
        '并发测试', '安全测试', '配置依赖测试', '状态同步测试', '流程闭环测试'
    ];

    return (
        <div>
            <div className="card-header">
                <div className="card-title">测试用例 - {project.name}</div>
                <div>
                    <button className="btn btn-secondary" style={{ marginRight: 8 }} onClick={() => handleExport('excel')}>
                        导出Excel
                    </button>
                    <button className="btn btn-secondary" style={{ marginRight: 8 }} onClick={() => handleExport('json')}>
                        导出JSON
                    </button>
                    <button className="btn btn-secondary" onClick={() => handleExport('html')}>
                        导出HTML
                    </button>
                </div>
            </div>

            <div className="filter-bar">
                <div className="filter-item">
                    <span className="filter-label">优先级:</span>
                    <select 
                        className="form-select" 
                        style={{ width: 120 }}
                        value={filters.priority}
                        onChange={e => setFilters({ ...filters, priority: e.target.value })}
                    >
                        <option value="">全部</option>
                        <option value="P0">P0</option>
                        <option value="P1">P1</option>
                        <option value="P2">P2</option>
                    </select>
                </div>
                <div className="filter-item">
                    <span className="filter-label">类型:</span>
                    <select 
                        className="form-select" 
                        style={{ width: 150 }}
                        value={filters.test_type}
                        onChange={e => setFilters({ ...filters, test_type: e.target.value })}
                    >
                        <option value="">全部</option>
                        {testTypes.map(type => (
                            <option key={type} value={type}>{type}</option>
                        ))}
                    </select>
                </div>
                <div className="filter-item">
                    <span className="filter-label">状态:</span>
                    <select 
                        className="form-select" 
                        style={{ width: 120 }}
                        value={filters.status}
                        onChange={e => setFilters({ ...filters, status: e.target.value })}
                    >
                        <option value="">全部</option>
                        <option value="draft">草稿</option>
                        <option value="ready">就绪</option>
                        <option value="passed">通过</option>
                        <option value="failed">失败</option>
                        <option value="blocked">阻塞</option>
                    </select>
                </div>
            </div>

            {loading ? (
                <LoadingOverlay />
            ) : testcases.length === 0 ? (
                <EmptyState 
                    icon="📝" 
                    title="暂无测试用例" 
                    description="请先上传文档并生成测试用例" 
                />
            ) : (
                <div className="table-container">
                    <table className="table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>用例编号</th>
                                <th>测试名称</th>
                                <th>优先级</th>
                                <th>测试类型</th>
                                <th>状态</th>
                                <th>创建时间</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                            {testcases.map(tc => (
                                <tr key={tc.id}>
                                    <td>{tc.id}</td>
                                    <td>{tc.tc_id || '-'}</td>
                                    <td>{tc.name}</td>
                                    <td>{getPriorityTag(tc.priority)}</td>
                                    <td>{tc.test_type}</td>
                                    <td>{tc.status}</td>
                                    <td>{formatDate(tc.created_at)}</td>
                                    <td>
                                        <button 
                                            className="btn btn-secondary"
                                            onClick={() => setSelectedTestCase(tc)}
                                        >
                                            查看
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

            {selectedTestCase && (
                <Modal
                    title={`测试用例详情 - ${selectedTestCase.tc_id || selectedTestCase.id}`}
                    onClose={() => setSelectedTestCase(null)}
                >
                    <div className="testcase-detail">
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">测试名称</div>
                            <div className="testcase-detail-value">{selectedTestCase.name}</div>
                        </div>
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">优先级</div>
                            <div className="testcase-detail-value">{getPriorityTag(selectedTestCase.priority)}</div>
                        </div>
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">测试类型</div>
                            <div className="testcase-detail-value">{selectedTestCase.test_type}</div>
                        </div>
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">前置条件</div>
                            <div className="testcase-detail-value">{selectedTestCase.precondition || '无'}</div>
                        </div>
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">测试步骤</div>
                            <div className="testcase-detail-value">
                                <pre>{selectedTestCase.steps}</pre>
                            </div>
                        </div>
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">预期结果</div>
                            <div className="testcase-detail-value">{selectedTestCase.expected_result}</div>
                        </div>
                    </div>
                </Modal>
            )}
        </div>
    );
};

// 主应用组件
const App: React.FC = () => {
    const [currentView, setCurrentView] = useState<ViewType>('projects');
    const [selectedProject, setSelectedProject] = useState<Project | null>(null);
    const [toasts, setToasts] = useState<Toast[]>([]);
    const [apiStatus, setApiStatus] = useState<'checking' | 'online' | 'offline'>('checking');

    useEffect(() => {
        checkApiStatus();
    }, []);

    const checkApiStatus = async () => {
        try {
            await axios.get('http://localhost:8000/health');
            setApiStatus('online');
        } catch {
            setApiStatus('offline');
        }
    };

    const showToast = (message: string, type: Toast['type']) => {
        const id = Date.now().toString();
        setToasts(prev => [...prev, { id, message, type }]);
    };

    const removeToast = (id: string) => {
        setToasts(prev => prev.filter(t => t.id !== id));
    };

    const handleSelectProject = (project: Project) => {
        setSelectedProject(project);
        setCurrentView('documents');
    };

    const renderContent = () => {
        switch (currentView) {
            case 'projects':
                return (
                    <div className="card">
                        <ProjectManager 
                            onSelectProject={handleSelectProject}
                            onShowToast={showToast}
                        />
                    </div>
                );
            case 'documents':
                if (!selectedProject) {
                    return (
                        <div className="card">
                            <EmptyState 
                                icon="📁" 
                                title="请先选择项目" 
                                description="在项目管理页面选择一个项目来管理文档" 
                            />
                        </div>
                    );
                }
                return (
                    <div className="card">
                        <DocumentUpload 
                            project={selectedProject}
                            onShowToast={showToast}
                        />
                    </div>
                );
            case 'testcases':
                if (!selectedProject) {
                    return (
                        <div className="card">
                            <EmptyState 
                                icon="📝" 
                                title="请先选择项目" 
                                description="在项目管理页面选择一个项目来查看测试用例" 
                            />
                        </div>
                    );
                }
                return (
                    <div className="card">
                        <TestCaseManager 
                            project={selectedProject}
                            onShowToast={showToast}
                        />
                    </div>
                );
            default:
                return null;
        }
    };

    return (
        <div className="app">
            <header className="header">
                <h1>🎮 游戏策划案测试用例生成系统</h1>
                <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                    <div style={{ 
                        display: 'flex', 
                        alignItems: 'center', 
                        gap: 8,
                        fontSize: 14,
                        opacity: 0.9
                    }}>
                        <span style={{ 
                            width: 8, 
                            height: 8, 
                            borderRadius: '50%',
                            background: apiStatus === 'online' ? '#5cb85c' : apiStatus === 'offline' ? '#d9534f' : '#f0ad4e'
                        }}></span>
                        API {apiStatus === 'online' ? '在线' : apiStatus === 'offline' ? '离线' : '检查中'}
                    </div>
                    <nav className="nav-tabs">
                        <button 
                            className={`nav-tab ${currentView === 'projects' ? 'active' : ''}`}
                            onClick={() => setCurrentView('projects')}
                        >
                            项目管理
                        </button>
                        <button 
                            className={`nav-tab ${currentView === 'documents' ? 'active' : ''}`}
                            onClick={() => setCurrentView('documents')}
                            disabled={!selectedProject}
                        >
                            文档管理
                        </button>
                        <button 
                            className={`nav-tab ${currentView === 'testcases' ? 'active' : ''}`}
                            onClick={() => setCurrentView('testcases')}
                            disabled={!selectedProject}
                        >
                            测试用例
                        </button>
                    </nav>
                </div>
            </header>

            <main className="main-content">
                {apiStatus === 'offline' && (
                    <div className="card" style={{ marginBottom: 24, background: '#fff3e0', border: '1px solid #ff9800' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                            <span style={{ fontSize: 24 }}>⚠️</span>
                            <div>
                                <div style={{ fontWeight: 600, color: '#e65100' }}>后端服务未连接</div>
                                <div style={{ fontSize: 14, color: '#666' }}>
                                    请确保后端服务已启动: <code>cd d:\yanqu\backend && .\venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000</code>
                                </div>
                            </div>
                        </div>
                    </div>
                )}
                {renderContent()}
            </main>

            <ToastContainer toasts={toasts} onRemove={removeToast} />
        </div>
    );
};

// 渲染应用
const root = ReactDOM.createRoot(document.getElementById('root')!);
root.render(<App />);
