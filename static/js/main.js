// =============================================
// 校园网络舆情监测与分析平台 - 主JavaScript文件
// =============================================

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 自动关闭Flash消息
    autoCloseFlashMessages();
    
    // 初始化所有ECharts图表自适应
    initChartResize();
    
    // 添加确认对话框功能
    initConfirmDialogs();
});

// =============================================
// Flash消息自动关闭
// =============================================
function autoCloseFlashMessages() {
    var flashMessages = document.querySelectorAll('.flash-messages .alert');
    flashMessages.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

// =============================================
// 图表自适应
// =============================================
function initChartResize() {
    var charts = [];
    
    // 收集页面上所有ECharts实例
    if (typeof echarts !== 'undefined') {
        var chartElements = document.querySelectorAll('[id$="Chart"]');
        chartElements.forEach(function(el) {
            try {
                var chart = echarts.getInstanceByDom(el);
                if (chart) {
                    charts.push(chart);
                }
            } catch(e) {
                console.warn('Chart init error:', e);
            }
        });
    }
    
    // 窗口大小变化时自适应
    var resizeTimer = null;
    window.addEventListener('resize', function() {
        if (resizeTimer) {
            clearTimeout(resizeTimer);
        }
        resizeTimer = setTimeout(function() {
            charts.forEach(function(chart) {
                try {
                    chart.resize();
                } catch(e) {
                    console.warn('Chart resize error:', e);
                }
            });
        }, 200);
    });
}

// =============================================
// 确认对话框
// =============================================
function initConfirmDialogs() {
    // 所有需要确认的表单
    document.querySelectorAll('form[onsubmit*="confirm"]').forEach(function(form) {
        var originalSubmit = form.onsubmit;
        form.onsubmit = function(e) {
            if (typeof originalSubmit === 'function') {
                return originalSubmit.call(form, e);
            }
            return true;
        };
    });
}

// =============================================
// AJAX工具函数
// =============================================
function fetchJSON(url, options) {
    options = options || {};
    return fetch(url, {
        method: options.method || 'GET',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest',
            ...options.headers
        },
        body: options.body ? JSON.stringify(options.body) : undefined
    }).then(function(response) {
        if (!response.ok) {
            throw new Error('HTTP error: ' + response.status);
        }
        return response.json();
    });
}

// =============================================
// 格式化工具
// =============================================
function formatNumber(num) {
    if (num >= 10000) {
        return (num / 10000).toFixed(1) + '万';
    }
    return num.toString();
}

function formatDate(dateStr) {
    if (!dateStr) return '-';
    var date = new Date(dateStr);
    var month = (date.getMonth() + 1).toString().padStart(2, '0');
    var day = date.getDate().toString().padStart(2, '0');
    var hours = date.getHours().toString().padStart(2, '0');
    var minutes = date.getMinutes().toString().padStart(2, '0');
    return month + '-' + day + ' ' + hours + ':' + minutes;
}

// =============================================
// 页面特定功能
// =============================================

// 数据采集页面 - 显示加载状态
function showCrawlLoading() {
    var btn = document.querySelector('form[action*="crawl/run"] button[type="submit"]');
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span class="loading-spinner"></span> 采集中...';
    }
}

// 关键词管理 - 批量操作
function toggleKeyword(keywordId) {
    var form = document.querySelector('.toggle-form-' + keywordId);
    if (form) {
        form.submit();
    }
}

// =============================================
// 页面离开警告
// =============================================
var formChanged = false;

function markFormChanged() {
    formChanged = true;
}

function resetFormChanged() {
    formChanged = false;
}

// 监听表单变化
document.addEventListener('change', function(e) {
    if (e.target.matches('form input, form select, form textarea')) {
        formChanged = true;
    }
});

// =============================================
// 控制台欢迎信息
// =============================================
console.log('%c 校园网络舆情监测与分析平台 v1.0 ', 
    'background: #0d6efd; color: white; font-size: 16px; padding: 10px; border-radius: 4px;');
console.log('%c 网络空间安全专业 课程设计 2026 ', 
    'color: #6c757d; font-size: 12px;');