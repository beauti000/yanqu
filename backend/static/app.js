// 主应用组件 (纯JavaScript版本)

const { useState, useEffect, useCallback } = React;

// API配置
const API_BASE_URL = 'http://localhost:8000/api';

// 工具函数
const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

const formatDate = (dateStr) => {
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

// 分析结果展示组件 - 表格布局版本
const AnalysisResultViewer = ({ analysisResult, onClose }) => {
    // 通用表格渲染函数
    const renderTable = (data, columns, emptyText = '无数据') => {
        if (!data || data.length === 0) {
            return <p style={{ color: '#999', padding: 16, textAlign: 'center' }}>{emptyText}</p>;
        }
        
        return (
            <div className="table-container" style={{ marginBottom: 16 }}>
                <table className="table" style={{ fontSize: 14 }}>
                    <thead>
                        <tr style={{ background: '#f5f5f5' }}>
                            {columns.map((col, idx) => (
                                <th key={idx} style={{ 
                                    padding: '10px 12px', 
                                    textAlign: 'left', 
                                    fontWeight: 600,
                                    borderBottom: '2px solid #e8e8e8',
                                    whiteSpace: 'nowrap'
                                }}>
                                    {col.header}
                                </th>
                            ))}
                        </tr>
                    </thead>
                    <tbody>
                        {data.map((item, rowIdx) => (
                            <tr key={rowIdx} style={{ borderBottom: '1px solid #f0f0f0' }}>
                                {columns.map((col, colIdx) => (
                                    <td key={colIdx} style={{ 
                                        padding: '10px 12px',
                                        verticalAlign: 'top'
                                    }}>
                                        {col.render ? col.render(item) : item[col.key] || '-'}
                                    </td>
                                ))}
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        );
    };

    // 功能点表格
    const renderFeaturesTable = (features) => {
        const columns = [
            { header: '序号', key: 'index', render: (item, idx) => idx + 1 },
            { header: '功能名称', key: 'name' },
            { header: '功能描述', key: 'description' },
            { header: '类型', key: 'type', render: (item) => (
                <span className="tag" style={{ 
                    background: item.type === '核心功能' ? '#e6f7ff' : '#f6ffed',
                    color: item.type === '核心功能' ? '#1890ff' : '#52c41a',
                    border: `1px solid ${item.type === '核心功能' ? '#91d5ff' : '#b7eb8f'}`
                }}>{item.type}</span>
            )}
        ];
        return renderTable(features, columns, '暂无功能点数据');
    };

    // 业务规则表格
    const renderBusinessRulesTable = (rules) => {
        const columns = [
            { header: '序号', key: 'index', render: (item, idx) => idx + 1 },
            { header: '规则名称', key: 'rule' },
            { header: '条件', key: 'condition' },
            { header: '动作', key: 'action' }
        ];
        return renderTable(rules, columns, '暂无业务规则数据');
    };

    // 边界场景表格
    const renderEdgeCasesTable = (cases) => {
        const columns = [
            { header: '序号', key: 'index', render: (item, idx) => idx + 1 },
            { header: '场景描述', key: 'scenario' },
            { header: '输入条件', key: 'input' },
            { header: '预期结果', key: 'expected' }
        ];
        return renderTable(cases, columns, '暂无边界场景数据');
    };

    // 异常场景表格
    const renderExceptionScenariosTable = (scenarios) => {
        const columns = [
            { header: '序号', key: 'index', render: (item, idx) => idx + 1 },
            { header: '异常场景', key: 'scenario' },
            { header: '异常原因', key: 'cause' },
            { header: '影响范围', key: 'impact' }
        ];
        return renderTable(scenarios, columns, '暂无异常场景数据');
    };

    // 用户流程表格
    const renderUserFlowsTable = (flows) => {
        const columns = [
            { header: '序号', key: 'index', render: (item, idx) => idx + 1 },
            { header: '流程名称', key: 'flow_name' },
            { header: '流程步骤', key: 'steps', render: (item) => (
                <ol style={{ margin: 0, paddingLeft: 16 }}>
                    {item.steps?.map((step, idx) => (
                        <li key={idx} style={{ marginBottom: 4 }}>{step}</li>
                    ))}
                </ol>
            )}
        ];
        return renderTable(flows, columns, '暂无用户流程数据');
    };

    // 数据要求表格
    const renderDataRequirementsTable = (requirements) => {
        const columns = [
            { header: '序号', key: 'index', render: (item, idx) => idx + 1 },
            { header: '数据类型', key: 'data_type' },
            { header: '约束条件', key: 'constraints' },
            { header: '验证规则', key: 'validation_rules' }
        ];
        return renderTable(requirements, columns, '暂无数据要求数据');
    };

    // 集成点表格
    const renderIntegrationPointsTable = (points) => {
        const columns = [
            { header: '序号', key: 'index', render: (item, idx) => idx + 1 },
            { header: '集成组件', key: 'component' },
            { header: '集成类型', key: 'integration_type' },
            { header: '风险等级', key: 'risk_level', render: (item) => {
                const riskColors = {
                    '高': { bg: '#fff1f0', color: '#cf1322', border: '#ffa39e' },
                    '中': { bg: '#fff7e6', color: '#d46b08', border: '#ffd591' },
                    '低': { bg: '#f6ffed', color: '#389e0d', border: '#b7eb8f' }
                };
                const style = riskColors[item.risk_level] || riskColors['低'];
                return (
                    <span className="tag" style={{ 
                        background: style.bg, 
                        color: style.color,
                        border: `1px solid ${style.border}`
                    }}>{item.risk_level}</span>
                );
            }}
        ];
        return renderTable(points, columns, '暂无集成点数据');
    };

    return (
        <Modal
            title="📊 文档分析结果"
            onClose={onClose}
            footer={
                <button className="btn btn-secondary" onClick={onClose}>
                    关闭
                </button>
            }
        >
            <div style={{ maxHeight: '70vh', overflow: 'auto' }}>
                {/* 统计概览 */}
                <div style={{ 
                    display: 'grid', 
                    gridTemplateColumns: 'repeat(4, 1fr)', 
                    gap: 12, 
                    marginBottom: 24,
                    padding: 16,
                    background: '#fafafa',
                    borderRadius: 8
                }}>
                    <div style={{ textAlign: 'center' }}>
                        <div style={{ fontSize: 24, fontWeight: 600, color: '#1890ff' }}>
                            {analysisResult.features?.length || 0}
                        </div>
                        <div style={{ fontSize: 12, color: '#666' }}>功能点</div>
                    </div>
                    <div style={{ textAlign: 'center' }}>
                        <div style={{ fontSize: 24, fontWeight: 600, color: '#52c41a' }}>
                            {analysisResult.business_rules?.length || 0}
                        </div>
                        <div style={{ fontSize: 12, color: '#666' }}>业务规则</div>
                    </div>
                    <div style={{ textAlign: 'center' }}>
                        <div style={{ fontSize: 24, fontWeight: 600, color: '#fa8c16' }}>
                            {analysisResult.edge_cases?.length || 0}
                        </div>
                        <div style={{ fontSize: 12, color: '#666' }}>边界场景</div>
                    </div>
                    <div style={{ textAlign: 'center' }}>
                        <div style={{ fontSize: 24, fontWeight: 600, color: '#f5222d' }}>
                            {analysisResult.exception_scenarios?.length || 0}
                        </div>
                        <div style={{ fontSize: 12, color: '#666' }}>异常场景</div>
                    </div>
                </div>

                {/* 功能点列表 */}
                <div style={{ marginBottom: 24 }}>
                    <h3 style={{ marginBottom: 12, color: '#1890ff', fontSize: 16, fontWeight: 600 }}>
                        📋 功能点列表
                    </h3>
                    {renderFeaturesTable(analysisResult.features)}
                </div>

                {/* 业务规则 */}
                <div style={{ marginBottom: 24 }}>
                    <h3 style={{ marginBottom: 12, color: '#52c41a', fontSize: 16, fontWeight: 600 }}>
                        📜 业务规则
                    </h3>
                    {renderBusinessRulesTable(analysisResult.business_rules)}
                </div>

                {/* 边界场景 */}
                <div style={{ marginBottom: 24 }}>
                    <h3 style={{ marginBottom: 12, color: '#fa8c16', fontSize: 16, fontWeight: 600 }}>
                        🔍 边界场景
                    </h3>
                    {renderEdgeCasesTable(analysisResult.edge_cases)}
                </div>

                {/* 异常场景 */}
                <div style={{ marginBottom: 24 }}>
                    <h3 style={{ marginBottom: 12, color: '#f5222d', fontSize: 16, fontWeight: 600 }}>
                        ⚠️ 异常场景
                    </h3>
                    {renderExceptionScenariosTable(analysisResult.exception_scenarios)}
                </div>

                {/* 用户流程 */}
                <div style={{ marginBottom: 24 }}>
                    <h3 style={{ marginBottom: 12, color: '#13c2c2', fontSize: 16, fontWeight: 600 }}>
                        👤 用户流程
                    </h3>
                    {renderUserFlowsTable(analysisResult.user_flows)}
                </div>

                {/* 数据要求 */}
                <div style={{ marginBottom: 24 }}>
                    <h3 style={{ marginBottom: 12, color: '#722ed1', fontSize: 16, fontWeight: 600 }}>
                        📊 数据要求
                    </h3>
                    {renderDataRequirementsTable(analysisResult.data_requirements)}
                </div>

                {/* 集成点 */}
                <div style={{ marginBottom: 24 }}>
                    <h3 style={{ marginBottom: 12, color: '#eb2f96', fontSize: 16, fontWeight: 600 }}>
                        🔗 集成点
                    </h3>
                    {renderIntegrationPointsTable(analysisResult.integration_points)}
                </div>
            </div>
        </Modal>
    );
};

// 文档测试用例列表模态框组件
const DocumentTestcaseModal = ({ testcases, total, filters, onFilterChange, onClose, onShowToast, documentId }) => {
    const testTypes = ['功能测试', '逻辑测试', '配置测试', '异常测试', '性能测试', 'UI测试'];
    const [exporting, setExporting] = useState(false);
    
    const getPriorityTag = (priority) => {
        const colors = {
            'P0': { bg: '#fff1f0', color: '#cf1322', border: '#ffccc7' },
            'P1': { bg: '#fff7e6', color: '#d46b08', border: '#ffd591' },
            'P2': { bg: '#f6ffed', color: '#389e0d', border: '#b7eb8f' },
            'P3': { bg: '#f0f5ff', color: '#1890ff', border: '#91caff' }
        };
        const style = colors[priority] || { bg: '#f5f5f5', color: '#666', border: '#d9d9d9' };
        return (
            <span style={{
                padding: '2px 8px',
                borderRadius: 4,
                background: style.bg,
                color: style.color,
                border: `1px solid ${style.border}`,
                fontSize: 12,
                fontWeight: 600,
                whiteSpace: 'nowrap'
            }}>
                {priority}
            </span>
        );
    };

    const renderSteps = (steps) => {
        if (!steps) return '-';
        const lines = steps.split('\n').filter(line => line.trim());
        return (
            <ol style={{ margin: 0, paddingLeft: 16, fontSize: 13 }}>
                {lines.map((line, idx) => (
                    <li key={idx} style={{ marginBottom: 2 }}>{line.replace(/^\d+\.\s*/, '')}</li>
                ))}
            </ol>
        );
    };

    return (
        <Modal
            title={`📝 测试用例列表（共 ${total} 个）`}
            onClose={onClose}
            maxWidth="1400px"
            footer={
                <button className="btn btn-secondary" onClick={onClose}>
                    关闭
                </button>
            }
        >
            <div style={{ display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' }}>
                {/* 筛选栏 */}
                <div style={{
                    display: 'flex',
                    gap: 12,
                    padding: '12px 0',
                    flexShrink: 0,
                    alignItems: 'center',
                    flexWrap: 'wrap'
                }}>
                    <span style={{ fontWeight: 600, color: '#333' }}>筛选条件:</span>
                    <select
                        className="form-select"
                        style={{ width: 120 }}
                        value={filters.priority}
                        onChange={e => onFilterChange('priority', e.target.value)}
                    >
                        <option value="">全部优先级</option>
                        <option value="P0">P0</option>
                        <option value="P1">P1</option>
                        <option value="P2">P2</option>
                        <option value="P3">P3</option>
                    </select>
                    <select
                        className="form-select"
                        style={{ width: 150 }}
                        value={filters.test_type}
                        onChange={e => onFilterChange('test_type', e.target.value)}
                    >
                        <option value="">全部类型</option>
                        {testTypes.map(type => (
                            <option key={type} value={type}>{type}</option>
                        ))}
                    </select>
                    <select
                        className="form-select"
                        style={{ width: 120 }}
                        value={filters.status}
                        onChange={e => onFilterChange('status', e.target.value)}
                    >
                        <option value="">全部状态</option>
                        <option value="draft">草稿</option>
                        <option value="ready">就绪</option>
                        <option value="passed">通过</option>
                        <option value="failed">失败</option>
                        <option value="blocked">阻塞</option>
                    </select>
                    {(filters.priority || filters.test_type || filters.status) && (
                        <button
                            className="btn btn-secondary"
                            style={{ padding: '4px 12px', fontSize: 12 }}
                            onClick={() => onFilterChange('priority', '')}
                        >
                            重置筛选
                        </button>
                    )}
                    <button
                        className="btn btn-success"
                        style={{ 
                            padding: '4px 12px', 
                            fontSize: 12, 
                            marginLeft: 'auto',
                            opacity: exporting ? 0.6 : 1,
                            cursor: exporting ? 'not-allowed' : 'pointer'
                        }}
                        disabled={exporting || total === 0}
                        onClick={async () => {
                            if (!documentId) {
                                onShowToast('文档ID无效', 'error');
                                return;
                            }
                            setExporting(true);
                            try {
                                const params = new URLSearchParams();
                                if (filters.priority) params.append('priority', filters.priority);
                                if (filters.test_type) params.append('test_type', filters.test_type);
                                if (filters.status) params.append('status', filters.status);
                                const queryString = params.toString();
                                const url = `${API_BASE_URL}/testcases/document/${documentId}/export/excel${queryString ? '?' + queryString : ''}`;
                                
                                const response = await axios.post(url, {}, { responseType: 'blob' });
                                
                                // 创建下载链接
                                const blob = new Blob([response.data], { 
                                    type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' 
                                });
                                const downloadUrl = window.URL.createObjectURL(blob);
                                const link = document.createElement('a');
                                link.href = downloadUrl;
                                link.download = `testcases_${documentId}.xlsx`;
                                document.body.appendChild(link);
                                link.click();
                                document.body.removeChild(link);
                                window.URL.revokeObjectURL(downloadUrl);
                                
                                onShowToast(`成功导出 ${total} 条测试用例`, 'success');
                            } catch (error) {
                                console.error('导出Excel失败:', error);
                                onShowToast('导出Excel失败，请重试', 'error');
                            } finally {
                                setExporting(false);
                            }
                        }}
                    >
                        {exporting ? '导出中...' : '导出Excel'}
                    </button>
                </div>

                {/* 统计信息 */}
                <div style={{
                    display: 'grid',
                    gridTemplateColumns: 'repeat(4, 1fr)',
                    gap: 12,
                    paddingBottom: 12,
                    flexShrink: 0
                }}>
                    <div style={{
                        textAlign: 'center',
                        padding: 10,
                        background: '#e6f7ff',
                        borderRadius: 8,
                        border: '1px solid #91d5ff'
                    }}>
                        <div style={{ fontSize: 20, fontWeight: 600, color: '#1890ff' }}>{total}</div>
                        <div style={{ fontSize: 11, color: '#1890ff' }}>总计</div>
                    </div>
                    <div style={{
                        textAlign: 'center',
                        padding: 10,
                        background: '#fff7e6',
                        borderRadius: 8,
                        border: '1px solid #ffd591'
                    }}>
                        <div style={{ fontSize: 20, fontWeight: 600, color: '#fa8c16' }}>
                            {testcases.filter(t => t.priority === 'P0').length}
                        </div>
                        <div style={{ fontSize: 11, color: '#fa8c16' }}>P0优先</div>
                    </div>
                    <div style={{
                        textAlign: 'center',
                        padding: 10,
                        background: '#f6ffed',
                        borderRadius: 8,
                        border: '1px solid #b7eb8f'
                    }}>
                        <div style={{ fontSize: 20, fontWeight: 600, color: '#52c41a' }}>
                            {testcases.filter(t => t.priority === 'P1').length}
                        </div>
                        <div style={{ fontSize: 11, color: '#52c41a' }}>P1优先</div>
                    </div>
                    <div style={{
                        textAlign: 'center',
                        padding: 10,
                        background: '#fff1f0',
                        borderRadius: 8,
                        border: '1px solid #ffccc7'
                    }}>
                        <div style={{ fontSize: 20, fontWeight: 600, color: '#f5222d' }}>
                            {testcases.filter(t => t.status === 'failed').length}
                        </div>
                        <div style={{ fontSize: 11, color: '#f5222d' }}>失败</div>
                    </div>
                </div>

                {/* 测试用例表格 - 唯一可滚动区域 */}
                {testcases.length === 0 ? (
                    <div style={{
                        textAlign: 'center',
                        padding: 48,
                        background: '#fafafa',
                        borderRadius: 8,
                        flex: 1
                    }}>
                        <div style={{ fontSize: 48, marginBottom: 16 }}>📋</div>
                        <div style={{ fontSize: 16, color: '#666', marginBottom: 8 }}>
                            暂无测试用例
                        </div>
                        <div style={{ fontSize: 13, color: '#999' }}>
                            请先点击"生成测试用例"按钮生成测试用例
                        </div>
                    </div>
                ) : (
                    <div style={{ flex: 1, overflow: 'hidden', minHeight: 0 }}>
                        <div style={{ height: '100%', overflow: 'auto', maxHeight: 'calc(90vh - 220px)' }}>
                            <table className="table" style={{ fontSize: 13, width: '100%', margin: 0, tableLayout: 'fixed' }}>
                                <thead style={{ position: 'sticky', top: 0, background: '#f5f5f5', zIndex: 1 }}>
                                    <tr>
                                        <th style={{ width: 90, whiteSpace: 'nowrap', padding: '10px 8px' }}>用例编号</th>
                                        <th style={{ minWidth: 180, padding: '10px 8px' }}>用例名称</th>
                                        <th style={{ width: 80, whiteSpace: 'nowrap', padding: '10px 8px' }}>优先级</th>
                                        <th style={{ width: 100, whiteSpace: 'nowrap', padding: '10px 8px' }}>测试类型</th>
                                        <th style={{ width: 180, padding: '10px 8px' }}>前置条件</th>
                                        <th style={{ minWidth: 200, padding: '10px 8px' }}>测试步骤</th>
                                        <th style={{ minWidth: 200, padding: '10px 8px' }}>预期结果</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {testcases.map((tc, idx) => (
                                        <tr key={tc.id} style={{
                                            borderBottom: '1px solid #f0f0f0',
                                            background: idx % 2 === 0 ? '#fff' : '#fafafa'
                                        }}>
                                            <td style={{ padding: '8px' }}>
                                                <span style={{
                                                    fontWeight: 600,
                                                    color: '#1890ff',
                                                    fontFamily: 'Monaco, Consolas, monospace',
                                                    fontSize: 12
                                                }}>
                                                    {tc.tc_id || '-'}
                                                </span>
                                            </td>
                                            <td style={{
                                                maxWidth: 180,
                                                overflow: 'hidden',
                                                textOverflow: 'ellipsis',
                                                whiteSpace: 'nowrap',
                                                padding: '8px'
                                            }} title={tc.name}>
                                                {tc.name}
                                            </td>
                                            <td style={{ padding: '8px', whiteSpace: 'nowrap' }}>{getPriorityTag(tc.priority)}</td>
                                            <td style={{ padding: '8px', whiteSpace: 'nowrap' }}>
                                                <span style={{
                                                    padding: '2px 6px',
                                                    borderRadius: 4,
                                                    background: '#f0f5ff',
                                                    color: '#1890ff',
                                                    fontSize: 12
                                                }}>
                                                    {tc.test_type}
                                                </span>
                                            </td>
                                            <td style={{
                                                maxWidth: 180,
                                                fontSize: 12,
                                                color: '#666',
                                                padding: '8px'
                                            }}>
                                                {tc.precondition ? (
                                                    <span title={tc.precondition} style={{
                                                        overflow: 'hidden',
                                                        textOverflow: 'ellipsis',
                                                        display: '-webkit-box',
                                                        WebkitLineClamp: 2,
                                                        WebkitBoxOrient: 'vertical'
                                                    }}>
                                                        {tc.precondition}
                                                    </span>
                                                ) : '-'}
                                            </td>
                                            <td style={{ fontSize: 12, minWidth: 200, padding: '8px' }}>
                                                {renderSteps(tc.steps)}
                                            </td>
                                            <td style={{
                                                fontSize: 12,
                                                minWidth: 200,
                                                color: '#333',
                                                padding: '8px'
                                            }}>
                                                <span style={{
                                                    overflow: 'hidden',
                                                    textOverflow: 'ellipsis',
                                                    display: '-webkit-box',
                                                    WebkitLineClamp: 3,
                                                    WebkitBoxOrient: 'vertical'
                                                }} title={tc.expected_result}>
                                                    {tc.expected_result || '-'}
                                                </span>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                )}
            </div>
        </Modal>
    );
};

// 模态框组件 - 增强版
const Modal = ({ title, onClose, children, footer, maxWidth }) => (
    <div className="modal-overlay" onClick={onClose} style={{ alignItems: 'center', justifyContent: 'center' }}>
        <div 
            className="modal" 
            onClick={e => e.stopPropagation()}
            style={{ 
                maxWidth: maxWidth || '1200px',
                width: '95vw',
                maxHeight: '90vh',
                display: 'flex',
                flexDirection: 'column'
            }}
        >
            <div className="modal-header" style={{ flexShrink: 0 }}>
                <div className="modal-title">{title}</div>
                <button className="modal-close" onClick={onClose}>&times;</button>
            </div>
            <div className="modal-body" style={{ flex: 1, overflow: 'hidden', padding: '16px' }}>{children}</div>
            {footer && <div className="modal-footer" style={{ flexShrink: 0 }}>{footer}</div>}
        </div>
    </div>
);

// 项目管理组件
const ProjectManager = ({ onSelectProject, onShowToast }) => {
    const [projects, setProjects] = useState([]);
    const [loading, setLoading] = useState(false);
    const [showCreateModal, setShowCreateModal] = useState(false);
    const [newProject, setNewProject] = useState({ name: '', description: '' });

    const fetchProjects = useCallback(async () => {
        setLoading(true);
        try {
            const response = await axios.get(`${API_BASE_URL}/projects/`);
            setProjects(response.data);
        } catch (error) {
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
            await axios.post(`${API_BASE_URL}/projects/`, newProject);
            onShowToast('项目创建成功', 'success');
            setShowCreateModal(false);
            setNewProject({ name: '', description: '' });
            fetchProjects();
        } catch (error) {
            onShowToast(error.message || '创建项目失败', 'error');
        }
    };

    const handleDelete = async (id) => {
        if (!confirm('确定要删除这个项目吗？这将同时删除所有关联的文档和测试用例。')) return;
        try {
            await axios.delete(`${API_BASE_URL}/projects/${id}`);
            onShowToast('项目删除成功', 'success');
            fetchProjects();
        } catch (error) {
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
const DocumentUpload = ({ project, onShowToast }) => {
    const [documents, setDocuments] = useState([]);
    const [loading, setLoading] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [dragOver, setDragOver] = useState(false);
    const [analyzingId, setAnalyzingId] = useState(null);
    const [generatingId, setGeneratingId] = useState(null);
    const [analysisResult, setAnalysisResult] = useState(null);
    const [showAnalysisModal, setShowAnalysisModal] = useState(false);
    const [testcaseData, setTestcaseData] = useState({ testcases: [], total: 0 });
    const [showTestcaseModal, setShowTestcaseModal] = useState(false);
    const [currentDocId, setCurrentDocId] = useState(null);
    const [tcFilters, setTcFilters] = useState({ priority: '', test_type: '', status: '' });

    const fetchDocuments = useCallback(async () => {
        setLoading(true);
        try {
            const response = await axios.get(`${API_BASE_URL}/documents/project/${project.id}`);
            setDocuments(response.data);
        } catch (error) {
            onShowToast(error.message || '获取文档列表失败', 'error');
        } finally {
            setLoading(false);
        }
    }, [project.id, onShowToast]);

    useEffect(() => {
        fetchDocuments();
    }, [fetchDocuments]);

    const handleFileSelect = async (files) => {
        if (!files || files.length === 0) return;
        
        const file = files[0];
        const allowedTypes = ['.docx', '.pdf', '.md', '.txt', '.xlsx', '.xls'];
        const fileExt = '.' + file.name.split('.').pop()?.toLowerCase();
        
        if (!allowedTypes.includes(fileExt)) {
            onShowToast('不支持的文件格式，请上传 .docx, .pdf, .md 或 .txt 文件', 'error');
            return;
        }

        setUploading(true);
        try {
            const formData = new FormData();
            formData.append('file', file);
            
            await axios.post(`${API_BASE_URL}/documents/upload/${project.id}`, formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            
            onShowToast('文档上传成功', 'success');
            fetchDocuments();
        } catch (error) {
            onShowToast(error.message || '上传失败', 'error');
        } finally {
            setUploading(false);
        }
    };

    const handleAnalyze = async (docId) => {
        setAnalyzingId(docId);
        try {
            await axios.post(`${API_BASE_URL}/documents/${docId}/analyze`);
            onShowToast('文档分析完成', 'success');
            fetchDocuments();
        } catch (error) {
            onShowToast(error.message || '分析失败', 'error');
        } finally {
            setAnalyzingId(null);
        }
    };

    const handleGenerate = async (docId) => {
        setGeneratingId(docId);
        try {
            await axios.post(`${API_BASE_URL}/documents/${docId}/generate`);
            onShowToast('测试用例生成完成', 'success');
            fetchDocuments();
        } catch (error) {
            onShowToast(error.message || '生成失败', 'error');
        } finally {
            setGeneratingId(null);
        }
    };

    const handleDelete = async (docId) => {
        if (!confirm('确定要删除这个文档吗？')) return;
        try {
            await axios.delete(`${API_BASE_URL}/documents/${docId}`);
            onShowToast('文档删除成功', 'success');
            fetchDocuments();
        } catch (error) {
            onShowToast(error.message || '删除失败', 'error');
        }
    };

    // 查看文档关联的测试用例列表
    const handleViewTestCases = async (docId) => {
        setCurrentDocId(docId);
        setTcFilters({ priority: '', test_type: '', status: '' });
        await fetchDocumentTestcases(docId);
        setShowTestcaseModal(true);
    };

    // 获取文档关联的测试用例
    const fetchDocumentTestcases = async (docId, filters = tcFilters) => {
        try {
            const params = {};
            if (filters.priority) params.priority = filters.priority;
            if (filters.test_type) params.test_type = filters.test_type;
            if (filters.status) params.status = filters.status;
            
            const response = await axios.get(`${API_BASE_URL}/testcases/document/${docId}`, { params });
            setTestcaseData({
                testcases: response.data.testcases || [],
                total: response.data.total || 0
            });
        } catch (error) {
            onShowToast(error.message || '获取测试用例失败', 'error');
            setTestcaseData({ testcases: [], total: 0 });
        }
    };

    // 筛选条件变化时重新获取数据
    const handleTcFilterChange = async (filterType, value) => {
        const newFilters = { ...tcFilters, [filterType]: value };
        setTcFilters(newFilters);
        if (currentDocId) {
            await fetchDocumentTestcases(currentDocId, newFilters);
        }
    };

    const getStatusTag = (status) => {
        const statusMap = {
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
                    支持格式: .docx, .pdf, .md, .txt, .xlsx, .xls
                </div>
                <input
                    id="file-input"
                    type="file"
                    style={{ display: 'none' }}
                    accept=".docx,.pdf,.md,.txt,.xlsx,.xls"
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
                                {(doc.status === 'analyzed' || doc.status === 'completed') && (
                                    <>
                                        <button 
                                            className="btn btn-info" 
                                            style={{ marginRight: 8 }}
                                            onClick={() => handleViewTestCases(doc.id)}
                                        >
                                            测试用例列表
                                        </button>
                                        <button 
                                            className="btn btn-success" 
                                            style={{ marginRight: 8 }}
                                            onClick={() => handleGenerate(doc.id)}
                                            disabled={generatingId === doc.id}
                                        >
                                            {generatingId === doc.id ? '生成中...' : '生成测试用例'}
                                        </button>
                                    </>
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

            {showAnalysisModal && analysisResult && (
                <AnalysisResultViewer 
                    analysisResult={analysisResult}
                    onClose={() => setShowAnalysisModal(false)}
                />
            )}

            {/* 测试用例列表模态框 */}
            {showTestcaseModal && (
                <DocumentTestcaseModal
                    testcases={testcaseData.testcases}
                    total={testcaseData.total}
                    filters={tcFilters}
                    onFilterChange={handleTcFilterChange}
                    onClose={() => setShowTestcaseModal(false)}
                    onShowToast={onShowToast}
                    documentId={currentDocId}
                />
            )}
        </div>
    );
};

// 测试用例管理组件
const TestCaseManager = ({ project, onShowToast }) => {
    const [testcases, setTestcases] = useState([]);
    const [loading, setLoading] = useState(false);
    const [filters, setFilters] = useState({
        priority: '',
        test_type: '',
        status: ''
    });
    const [selectedTestCase, setSelectedTestCase] = useState(null);

    const fetchTestCases = useCallback(async () => {
        setLoading(true);
        try {
            const params = {};
            if (filters.priority) params.priority = filters.priority;
            if (filters.test_type) params.test_type = filters.test_type;
            if (filters.status) params.status = filters.status;
            
            const response = await axios.get(`${API_BASE_URL}/testcases/project/${project.id}`, { params });
            setTestcases(response.data.testcases || []);
        } catch (error) {
            onShowToast(error.message || '获取测试用例失败', 'error');
        } finally {
            setLoading(false);
        }
    }, [project.id, filters, onShowToast]);

    useEffect(() => {
        fetchTestCases();
    }, [fetchTestCases]);

    const handleExport = async (format) => {
        try {
            let response;
            let filename;
            let mimeType;
            
            switch (format) {
                case 'excel':
                    response = await axios.post(`${API_BASE_URL}/export/project/${project.id}/excel`, {}, { responseType: 'blob' });
                    filename = `testcases_${project.id}.xlsx`;
                    mimeType = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
                    break;
                case 'json':
                    response = await axios.post(`${API_BASE_URL}/export/project/${project.id}/json`, {}, { responseType: 'blob' });
                    filename = `testcases_${project.id}.json`;
                    mimeType = 'application/json';
                    break;
                case 'html':
                    response = await axios.get(`${API_BASE_URL}/export/project/${project.id}/html`, { responseType: 'blob' });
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
        } catch (error) {
            onShowToast(error.message || '导出失败', 'error');
        }
    };

    const getPriorityTag = (priority) => {
        return <span className={`tag tag-${priority.toLowerCase()}`}>{priority}</span>;
    };

    const testTypes = [
        '功能测试', '逻辑测试', '配置测试', '异常测试', '性能测试', 'UI测试'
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
                                <th>用例ID</th>
                                <th>用例名称</th>
                                <th>前置条件</th>
                                <th>测试步骤</th>
                                <th>预期结果</th>
                                <th>优先级</th>
                                <th>测试类型</th>
                                <th>操作</th>
                            </tr>
                        </thead>
                        <tbody>
                            {testcases.map(tc => (
                                <tr key={tc.id}>
                                    <td>{tc.tc_id || '-'}</td>
                                    <td>{tc.name}</td>
                                    <td>{tc.precondition || '-'}</td>
                                    <td><pre style={{margin:0,whiteSpace:'pre-wrap'}}>{tc.steps}</pre></td>
                                    <td>{tc.expected_result}</td>
                                    <td>{getPriorityTag(tc.priority)}</td>
                                    <td>{tc.test_type}</td>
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
                            <div className="testcase-detail-label">用例ID</div>
                            <div className="testcase-detail-value">{selectedTestCase.tc_id || selectedTestCase.id}</div>
                        </div>
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">用例名称</div>
                            <div className="testcase-detail-value">{selectedTestCase.name}</div>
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
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">优先级</div>
                            <div className="testcase-detail-value">{getPriorityTag(selectedTestCase.priority)}</div>
                        </div>
                        <div className="testcase-detail-item">
                            <div className="testcase-detail-label">测试类型</div>
                            <div className="testcase-detail-value">{selectedTestCase.test_type}</div>
                        </div>
                    </div>
                </Modal>
            )}
        </div>
    );
};

// AI模型配置管理组件
const AIModelConfigManager = ({ onShowToast }) => {
    const [models, setModels] = useState([]);
    const [loading, setLoading] = useState(false);
    const [editingModel, setEditingModel] = useState(null);
    const [formData, setFormData] = useState({
        name: '',
        model_type: 'Qwen',
        api_key: '',
        api_url: '',
        model_version: '',
        input_price: 0,
        output_price: 0,
        is_enabled: false
    });
    const [saving, setSaving] = useState(false);
    const [showApiKey, setShowApiKey] = useState(false);
    const [filters, setFilters] = useState({
        model_type: '',
        is_enabled: ''
    });
    const [formErrors, setFormErrors] = useState({});

    const fetchModels = useCallback(async () => {
        setLoading(true);
        try {
            const response = await axios.get(`${API_BASE_URL}/ai-models/`);
            setModels(response.data);
        } catch (error) {
            onShowToast(error.message || '获取模型配置列表失败', 'error');
        } finally {
            setLoading(false);
        }
    }, [onShowToast]);

    useEffect(() => {
        fetchModels();
    }, [fetchModels]);

    const validateForm = () => {
        const errors = {};
        
        if (!formData.name.trim()) {
            errors.name = '配置名称不能为空';
        }
        
        if (!formData.api_key.trim()) {
            errors.api_key = 'API密钥不能为空';
        }
        
        if (!formData.api_url.trim()) {
            errors.api_url = 'API URL不能为空';
        } else if (!/^https?:\/\//.test(formData.api_url)) {
            errors.api_url = 'API URL必须以http://或https://开头';
        }
        
        if (formData.input_price < 0) {
            errors.input_price = '输入价格不能为负数';
        }
        
        if (formData.output_price < 0) {
            errors.output_price = '输出价格不能为负数';
        }
        
        setFormErrors(errors);
        return Object.keys(errors).length === 0;
    };

    const handleSave = async () => {
        if (!validateForm()) {
            onShowToast('请检查表单填写', 'error');
            return;
        }

        setSaving(true);
        try {
            if (editingModel) {
                // 更新模式
                await axios.put(`${API_BASE_URL}/ai-models/${editingModel.id}`, formData);
                onShowToast('模型配置更新成功', 'success');
            } else {
                // 新增模式
                await axios.post(`${API_BASE_URL}/ai-models/`, formData);
                onShowToast('模型配置创建成功', 'success');
            }
            resetForm();
            fetchModels();
        } catch (error) {
            onShowToast(error.response?.data?.detail || error.message || '保存失败', 'error');
        } finally {
            setSaving(false);
        }
    };

    const handleEdit = (model) => {
        setEditingModel(model);
        setFormData({
            name: model.name,
            model_type: model.model_type,
            api_key: '', // 不回填真实密钥
            api_url: model.api_url,
            model_version: model.model_version || '',
            input_price: model.input_price,
            output_price: model.output_price,
            is_enabled: model.is_enabled
        });
        setFormErrors({});
    };

    const handleDelete = async (id, name) => {
        if (!confirm(`确定要删除模型配置 "${name}" 吗？`)) return;
        
        try {
            await axios.delete(`${API_BASE_URL}/ai-models/${id}`);
            onShowToast('模型配置删除成功', 'success');
            if (editingModel && editingModel.id === id) {
                resetForm();
            }
            fetchModels();
        } catch (error) {
            onShowToast(error.message || '删除失败', 'error');
        }
    };

    const handleToggle = async (model) => {
        try {
            // 如果即将启用模型，显示确认提示
            if (!model.is_enabled) {
                const enabledCount = models.filter(m => m.is_enabled).length;
                let confirmMsg = `确定要启用 "${model.name}" 吗？`;
                
                if (enabledCount > 0) {
                    confirmMsg += `\n\n注意：启用此模型将自动禁用当前已启用的 ${enabledCount} 个模型。`;
                    confirmMsg += '\n系统同时只能启用一个模型。';
                }
                
                if (!window.confirm(confirmMsg)) {
                    return; // 用户取消操作
                }
            }
            
            await axios.patch(`${API_BASE_URL}/ai-models/${model.id}/toggle`);
            onShowToast(`模型已${model.is_enabled ? '禁用' : '启用'}${!model.is_enabled ? '，其他模型已自动禁用' : ''}`, 'success');
            fetchModels();
        } catch (error) {
            onShowToast(error.message || '切换状态失败', 'error');
        }
    };

    const resetForm = () => {
        setEditingModel(null);
        setFormData({
            name: '',
            model_type: 'Qwen',
            api_key: '',
            api_url: '',
            model_version: '',
            input_price: 0,
            output_price: 0,
            is_enabled: false
        });
        setFormErrors({});
    };

    const modelTypes = ['Qwen', 'DeepSeek', '通义千问', 'GPT-4', 'GLM', 'LongCat', '其他'];

    const filteredModels = models.filter(model => {
        if (filters.model_type && model.model_type !== filters.model_type) return false;
        if (filters.is_enabled !== '') {
            const enabled = filters.is_enabled === 'true';
            if (model.is_enabled !== enabled) return false;
        }
        return true;
    });

    return (
        <div>
            <div className="card-header">
                <div className="card-title">AI模型配置管理</div>
            </div>

            <div className="ai-models-layout">
                {/* 左侧表单区 */}
                <div className="ai-models-form-panel">
                    <div className="form-section">
                        <div className="form-section-title">基础信息</div>
                        
                        <div className="form-group">
                            <label className="form-label">配置名称 *</label>
                            <input
                                type="text"
                                className={`form-input ${formErrors.name ? 'form-input-error' : ''}`}
                                value={formData.name}
                                onChange={e => setFormData({ ...formData, name: e.target.value })}
                                placeholder="例如: qwen-turbo"
                            />
                            {formErrors.name && <div className="form-error">{formErrors.name}</div>}
                        </div>

                        <div className="form-group">
                            <label className="form-label">模型类型</label>
                            <select
                                className="form-select"
                                value={formData.model_type}
                                onChange={e => setFormData({ ...formData, model_type: e.target.value })}
                            >
                                {modelTypes.map(type => (
                                    <option key={type} value={type}>{type}</option>
                                ))}
                            </select>
                        </div>

                        <div className="form-group">
                            <label className="form-label">API密钥 *</label>
                            <div style={{ position: 'relative' }}>
                                <input
                                    type={showApiKey ? 'text' : 'password'}
                                    className={`form-input ${formErrors.api_key ? 'form-input-error' : ''}`}
                                    value={formData.api_key}
                                    onChange={e => setFormData({ ...formData, api_key: e.target.value })}
                                    placeholder="sk-..."
                                    style={{ paddingRight: '40px' }}
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowApiKey(!showApiKey)}
                                    style={{
                                        position: 'absolute',
                                        right: '8px',
                                        top: '50%',
                                        transform: 'translateY(-50%)',
                                        background: 'none',
                                        border: 'none',
                                        cursor: 'pointer',
                                        fontSize: '16px'
                                    }}
                                >
                                    {showApiKey ? '🙈' : '👁️'}
                                </button>
                            </div>
                            {formErrors.api_key && <div className="form-error">{formErrors.api_key}</div>}
                            {editingModel && <div style={{ fontSize: '12px', color: '#999', marginTop: '4px' }}>留空表示不修改密钥</div>}
                        </div>

                        <div className="form-group">
                            <label className="form-label">模型访问URL *</label>
                            <input
                                type="url"
                                className={`form-input ${formErrors.api_url ? 'form-input-error' : ''}`}
                                value={formData.api_url}
                                onChange={e => setFormData({ ...formData, api_url: e.target.value })}
                                placeholder="https://api.example.com/v1"
                            />
                            {formErrors.api_url && <div className="form-error">{formErrors.api_url}</div>}
                        </div>

                        <div className="form-group">
                            <label className="form-label">模型版本号</label>
                            <input
                                type="text"
                                className="form-input"
                                value={formData.model_version}
                                onChange={e => setFormData({ ...formData, model_version: e.target.value })}
                                placeholder="例如: v1.0"
                            />
                        </div>
                    </div>

                    <div className="form-section">
                        <div className="form-section-title">价格配置</div>
                        
                        <div className="form-group">
                            <label className="form-label">每百万Token输入价格（元）</label>
                            <input
                                type="number"
                                className={`form-input ${formErrors.input_price ? 'form-input-error' : ''}`}
                                value={formData.input_price}
                                onChange={e => setFormData({ ...formData, input_price: parseFloat(e.target.value) || 0 })}
                                min="0"
                                step="0.01"
                            />
                            {formErrors.input_price && <div className="form-error">{formErrors.input_price}</div>}
                        </div>

                        <div className="form-group">
                            <label className="form-label">每百万Token输出价格（元）</label>
                            <input
                                type="number"
                                className={`form-input ${formErrors.output_price ? 'form-input-error' : ''}`}
                                value={formData.output_price}
                                onChange={e => setFormData({ ...formData, output_price: parseFloat(e.target.value) || 0 })}
                                min="0"
                                step="0.01"
                            />
                            {formErrors.output_price && <div className="form-error">{formErrors.output_price}</div>}
                        </div>
                    </div>

                    <div style={{ display: 'flex', gap: '8px', marginTop: '16px' }}>
                        <button 
                            className="btn btn-primary" 
                            onClick={handleSave}
                            disabled={saving}
                            style={{ flex: 1 }}
                        >
                            {saving ? '保存中...' : (editingModel ? '更新配置' : '保存配置')}
                        </button>
                        <button 
                            className="btn btn-secondary" 
                            onClick={resetForm}
                            style={{ flex: 1 }}
                        >
                            重置
                        </button>
                    </div>
                </div>

                {/* 右侧列表区 */}
                <div className="ai-models-list-panel">
                    {/* 单一模型启用提示 */}
                    <div style={{
                        background: '#e8f4f8',
                        border: '1px solid #bee5eb',
                        borderRadius: '8px',
                        padding: '12px 16px',
                        marginBottom: '16px',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '12px'
                    }}>
                        <span style={{ fontSize: '20px' }}>ℹ️</span>
                        <div style={{ flex: 1 }}>
                            <div style={{ fontWeight: '600', color: '#0c5460', marginBottom: '4px' }}>
                                单一模型模式
                            </div>
                            <div style={{ fontSize: '13px', color: '#0c5460' }}>
                                系统同时只能启用一个AI模型。启用新模型时，当前已启用的模型将自动禁用。
                            </div>
                        </div>
                    </div>

                    <div className="filter-bar">
                        <div className="filter-item">
                            <span className="filter-label">模型类型:</span>
                            <select 
                                className="form-select" 
                                style={{ width: 140 }}
                                value={filters.model_type}
                                onChange={e => setFilters({ ...filters, model_type: e.target.value })}
                            >
                                <option value="">全部</option>
                                {modelTypes.map(type => (
                                    <option key={type} value={type}>{type}</option>
                                ))}
                            </select>
                        </div>
                        <div className="filter-item">
                            <span className="filter-label">启用状态:</span>
                            <select 
                                className="form-select" 
                                style={{ width: 120 }}
                                value={filters.is_enabled}
                                onChange={e => setFilters({ ...filters, is_enabled: e.target.value })}
                            >
                                <option value="">全部</option>
                                <option value="true">已启用</option>
                                <option value="false">已禁用</option>
                            </select>
                        </div>
                    </div>

                    {loading ? (
                        <LoadingOverlay />
                    ) : filteredModels.length === 0 ? (
                        <EmptyState 
                            icon="🤖" 
                            title="暂无模型配置" 
                            description="请在左侧添加AI模型配置" 
                        />
                    ) : (
                        <div className="table-container">
                            <table className="table">
                                <thead>
                                    <tr>
                                        <th>配置名称</th>
                                        <th>模型类型</th>
                                        <th>模型版本</th>
                                        <th>更新时间</th>
                                        <th>启用状态</th>
                                        <th>操作</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {filteredModels.map(model => (
                                        <tr key={model.id} style={{
                                            background: model.is_enabled ? '#f0f9ff' : 'transparent'
                                        }}>
                                            <td>
                                                <strong>{model.name}</strong>
                                                {model.is_enabled && (
                                                    <span style={{
                                                        marginLeft: '8px',
                                                        padding: '2px 6px',
                                                        background: '#10b981',
                                                        color: 'white',
                                                        borderRadius: '4px',
                                                        fontSize: '11px',
                                                        fontWeight: '600'
                                                    }}>
                                                        使用中
                                                    </span>
                                                )}
                                            </td>
                                            <td><span className="tag">{model.model_type}</span></td>
                                            <td>{model.model_version || '-'}</td>
                                            <td>{formatDate(model.updated_at)}</td>
                                            <td>
                                                <div 
                                                    className={`switch ${model.is_enabled ? 'active' : ''}`}
                                                    onClick={() => handleToggle(model)}
                                                >
                                                    <div className="switch-slider"></div>
                                                </div>
                                            </td>
                                            <td>
                                                <button 
                                                    className="btn btn-secondary" 
                                                    style={{ marginRight: 8, padding: '4px 12px', fontSize: '13px' }}
                                                    onClick={() => handleEdit(model)}
                                                >
                                                    编辑
                                                </button>
                                                <button 
                                                    className="btn btn-danger" 
                                                    style={{ padding: '4px 12px', fontSize: '13px' }}
                                                    onClick={() => handleDelete(model.id, model.name)}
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
                </div>
            </div>
        </div>
    );
};

// 主应用组件
const App = () => {
    const [currentView, setCurrentView] = useState('projects');
    const [selectedProject, setSelectedProject] = useState(null);
    const [toasts, setToasts] = useState([]);
    const [apiStatus, setApiStatus] = useState('checking');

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

    const showToast = (message, type) => {
        const id = Date.now().toString();
        setToasts(prev => [...prev, { id, message, type }]);
    };

    const removeToast = (id) => {
        setToasts(prev => prev.filter(t => t.id !== id));
    };

    const handleSelectProject = (project) => {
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
            case 'ai-models':
                return (
                    <div className="card">
                        <AIModelConfigManager 
                            onShowToast={showToast}
                        />
                    </div>
                );
            case 'help':
                return (
                    <div className="card">
                        <EmptyState 
                            icon="📚" 
                            title="帮助文档" 
                            description="帮助文档功能开发中..." 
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
                        <button 
                            className={`nav-tab ${currentView === 'ai-models' ? 'active' : ''}`}
                            onClick={() => setCurrentView('ai-models')}
                        >
                            模型配置
                        </button>
                        <button 
                            className={`nav-tab ${currentView === 'help' ? 'active' : ''}`}
                            onClick={() => setCurrentView('help')}
                        >
                            帮助文档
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
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
