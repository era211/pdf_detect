const AppState = {
    selectedFiles: { pdf1: null, pdf2: null },
    currentResult: null,
    reportDownloadUrl: null
};

const DOM = {
    uploadForm: document.getElementById('upload-form'),
    compareBtn: document.getElementById('compare-btn'),
    pdf1Input: document.getElementById('pdf1'),
    pdf2Input: document.getElementById('pdf2'),
    uploadArea1: document.getElementById('upload-area-1'),
    uploadArea2: document.getElementById('upload-area-2'),
    uploadContent1: document.querySelector('#upload-area-1 .upload-content'),
    uploadContent2: document.querySelector('#upload-area-2 .upload-content'),
    fileInfo1: document.getElementById('file-info-1'),
    fileInfo2: document.getElementById('file-info-2'),
    
    uploadSection: document.getElementById('upload-section'),
    loadingSection: document.getElementById('loading-section'),
    resultsSection: document.getElementById('results-section'),
    errorSection: document.getElementById('error-section'),
    
    loadingMessage: document.getElementById('loading-message'),
    errorMessage: document.getElementById('error-message'),
    
    statTotal: document.getElementById('stat-total'),
    statAdded: document.getElementById('stat-added'),
    statDeleted: document.getElementById('stat-deleted'),
    statModified: document.getElementById('stat-modified'),
    
    pdf1Filename: document.getElementById('pdf1-filename'),
    pdf1Pages: document.getElementById('pdf1-pages'),
    pdf1Words: document.getElementById('pdf1-words'),
    pdf2Filename: document.getElementById('pdf2-filename'),
    pdf2Pages: document.getElementById('pdf2-pages'),
    pdf2Words: document.getElementById('pdf2-words'),
    
    unifiedDiffContent: document.getElementById('unified-diff-content'),
    splitLeftContent: document.getElementById('split-left-content'),
    splitRightContent: document.getElementById('split-right-content'),
    sentenceDiffContent: document.getElementById('sentence-diff-content'),
    
    downloadReportBtn: document.getElementById('download-report-btn'),
    newCompareBtn: document.getElementById('new-compare-btn'),
    retryBtn: document.getElementById('retry-btn')
};

function init() {
    setupFileInputs();
    setupDragDrop();
    setupFormSubmit();
    setupButtons();
}

function setupFileInputs() {
    DOM.pdf1Input.addEventListener('change', (e) => handleFileSelect(e, 1));
    DOM.pdf2Input.addEventListener('change', (e) => handleFileSelect(e, 2));
}

function handleFileSelect(e, fileIndex) {
    const file = e.target.files[0];
    if (!file) return;
    
    if (!file.name.toLowerCase().endsWith('.pdf')) {
        showError('请选择 PDF 格式的文件');
        return;
    }
    
    AppState.selectedFiles[`pdf${fileIndex}`] = file;
    updateFileDisplay(fileIndex, file);
    checkCanCompare();
}

function updateFileDisplay(fileIndex, file) {
    const uploadArea = fileIndex === 1 ? DOM.uploadArea1 : DOM.uploadArea2;
    const uploadContent = fileIndex === 1 ? DOM.uploadContent1 : DOM.uploadContent2;
    const fileInfo = fileIndex === 1 ? DOM.fileInfo1 : DOM.fileInfo2;
    
    const fileName = fileInfo.querySelector('.file-name');
    const fileSize = fileInfo.querySelector('.file-size');
    
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    
    uploadContent.classList.add('d-none');
    fileInfo.classList.remove('d-none');
    uploadArea.classList.add('has-file');
}

function clearFileDisplay(fileIndex) {
    const uploadArea = fileIndex === 1 ? DOM.uploadArea1 : DOM.uploadArea2;
    const uploadContent = fileIndex === 1 ? DOM.uploadContent1 : DOM.uploadContent2;
    const fileInfo = fileIndex === 1 ? DOM.fileInfo1 : DOM.fileInfo2;
    const input = fileIndex === 1 ? DOM.pdf1Input : DOM.pdf2Input;
    
    uploadContent.classList.remove('d-none');
    fileInfo.classList.add('d-none');
    uploadArea.classList.remove('has-file');
    input.value = '';
    
    AppState.selectedFiles[`pdf${fileIndex}`] = null;
    checkCanCompare();
}

function setupDragDrop() {
    [DOM.uploadArea1, DOM.uploadArea2].forEach((area, index) => {
        const fileIndex = index + 1;
        
        area.addEventListener('dragover', (e) => {
            e.preventDefault();
            area.classList.add('dragover');
        });
        
        area.addEventListener('dragleave', (e) => {
            e.preventDefault();
            area.classList.remove('dragover');
        });
        
        area.addEventListener('drop', (e) => {
            e.preventDefault();
            area.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                const file = files[0];
                if (file.name.toLowerCase().endsWith('.pdf')) {
                    AppState.selectedFiles[`pdf${fileIndex}`] = file;
                    updateFileDisplay(fileIndex, file);
                    checkCanCompare();
                } else {
                    showError('请拖放 PDF 格式的文件');
                }
            }
        });
        
        area.addEventListener('click', (e) => {
            if (e.target.closest('.remove-file')) return;
            if (e.target.closest('button')) return;
            const input = fileIndex === 1 ? DOM.pdf1Input : DOM.pdf2Input;
            input.click();
        });
    });
}

function setupButtons() {
    document.querySelectorAll('.remove-file').forEach(btn => {
        btn.addEventListener('click', () => {
            const target = parseInt(btn.dataset.target);
            clearFileDisplay(target);
        });
    });
    
    DOM.newCompareBtn.addEventListener('click', resetToUpload);
    DOM.retryBtn.addEventListener('click', resetToUpload);
    DOM.downloadReportBtn.addEventListener('click', downloadReport);
}

function checkCanCompare() {
    const canCompare = AppState.selectedFiles.pdf1 && AppState.selectedFiles.pdf2;
    DOM.compareBtn.disabled = !canCompare;
}

function setupFormSubmit() {
    DOM.uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        if (!AppState.selectedFiles.pdf1 || !AppState.selectedFiles.pdf2) {
            showError('请选择两个 PDF 文件');
            return;
        }
        
        await submitCompare();
    });
}

async function submitCompare() {
    showLoading();
    
    const formData = new FormData();
    formData.append('pdf1', AppState.selectedFiles.pdf1);
    formData.append('pdf2', AppState.selectedFiles.pdf2);
    
    try {
        const response = await fetch('/api/compare', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '对比失败');
        }
        
        AppState.currentResult = data;
        AppState.reportDownloadUrl = data.report_download_url;
        
        hideLoading();
        showResults(data);
        
    } catch (error) {
        console.error('Compare error:', error);
        hideLoading();
        showError(error.message || '发生未知错误');
    }
}

function showLoading() {
    DOM.uploadSection.classList.add('d-none');
    DOM.loadingSection.classList.remove('d-none');
    DOM.resultsSection.classList.add('d-none');
    DOM.errorSection.classList.add('d-none');
    
    DOM.compareBtn.disabled = true;
    DOM.compareBtn.querySelector('.btn-text').classList.add('d-none');
    DOM.compareBtn.querySelector('.spinner-border').classList.remove('d-none');
    DOM.compareBtn.querySelector('.loading-text').classList.remove('d-none');
}

function hideLoading() {
    DOM.loadingSection.classList.add('d-none');
    
    DOM.compareBtn.disabled = false;
    DOM.compareBtn.querySelector('.btn-text').classList.remove('d-none');
    DOM.compareBtn.querySelector('.spinner-border').classList.add('d-none');
    DOM.compareBtn.querySelector('.loading-text').classList.add('d-none');
}

function showResults(data) {
    DOM.resultsSection.classList.remove('d-none');
    DOM.uploadSection.classList.add('d-none');
    
    updateStats(data.stats);
    updateFileInfo(data);
    renderUnifiedView(data.paragraph_diff);
    renderSplitView(data.paragraph_diff);
    renderSentenceView(data.sentence_diff);
    
    updateReportButton(data);
}

function updateReportButton(data) {
    const reportStatus = data.report_status;
    const reportDownloadUrl = data.report_download_url;
    const reportInfo = data.report_info || {};
    const reportError = data.report_error || '';
    
    const downloadBtn = DOM.downloadReportBtn;
    
    if (reportStatus === 'success' && reportDownloadUrl) {
        downloadBtn.classList.remove('d-none', 'btn-outline-danger', 'btn-outline-warning');
        downloadBtn.classList.add('btn-outline-success');
        downloadBtn.disabled = false;
        
        downloadBtn.innerHTML = `
            <i class="bi bi-download me-1"></i>下载 PDF 报告
        `;
        
        downloadBtn.onclick = function() {
            window.location.href = reportDownloadUrl;
        };
        
    } else if (reportStatus === 'failed') {
        downloadBtn.classList.remove('d-none', 'btn-outline-success', 'btn-outline-warning');
        downloadBtn.classList.add('btn-outline-danger');
        downloadBtn.disabled = true;
        
        downloadBtn.innerHTML = `
            <i class="bi bi-exclamation-triangle me-1"></i>报告生成失败
        `;
        
    } else if (reportDownloadUrl) {
        downloadBtn.classList.remove('d-none', 'btn-outline-danger', 'btn-outline-warning');
        downloadBtn.classList.add('btn-outline-success');
        downloadBtn.disabled = false;
        
        downloadBtn.innerHTML = `
            <i class="bi bi-download me-1"></i>下载 PDF 报告
        `;
        
        downloadBtn.onclick = function() {
            window.location.href = reportDownloadUrl;
        };
    } else {
        downloadBtn.classList.remove('d-none', 'btn-outline-success', 'btn-outline-danger');
        downloadBtn.classList.add('btn-outline-warning');
        downloadBtn.disabled = true;
        
        downloadBtn.innerHTML = `
            <i class="bi bi-exclamation-circle me-1"></i>报告未生成
        `;
    }
    
    console.log('Report info:', reportInfo);
    console.log('Font used:', reportInfo.font_used);
    console.log('Font registered:', reportInfo.font_registered);
}

function updateStats(stats) {
    DOM.statTotal.textContent = stats.total_segments;
    DOM.statAdded.textContent = stats.added;
    DOM.statDeleted.textContent = stats.deleted;
    DOM.statModified.textContent = stats.modified;
}

function updateFileInfo(data) {
    const pdf1Info = data.pdf1_info || {};
    const pdf2Info = data.pdf2_info || {};
    
    DOM.pdf1Filename.textContent = pdf1Info.filename || '-';
    DOM.pdf1Pages.textContent = pdf1Info.page_count || 0;
    DOM.pdf1Words.textContent = pdf1Info.word_count || 0;
    
    DOM.pdf2Filename.textContent = pdf2Info.filename || '-';
    DOM.pdf2Pages.textContent = pdf2Info.page_count || 0;
    DOM.pdf2Words.textContent = pdf2Info.word_count || 0;
}

function renderUnifiedView(diffResult) {
    if (!diffResult || diffResult.length === 0) {
        DOM.unifiedDiffContent.innerHTML = '<div class="text-center text-muted py-5">未检测到差异</div>';
        return;
    }
    
    let html = '';
    
    diffResult.forEach((segment, index) => {
        const type = segment.type;
        let content = '';
        let className = 'diff-segment';
        
        if (type === 'unchanged') {
            className += ' unchanged';
            content = escapeHtml(segment.content || '');
        } else if (type === 'added') {
            className += ' added';
            content = `<span class="diff-marker added-marker">+</span>${escapeHtml(segment.content || '')}`;
        } else if (type === 'deleted') {
            className += ' deleted';
            content = `<span class="diff-marker deleted-marker">-</span>${escapeHtml(segment.content || '')}`;
        } else if (type === 'modified') {
            className += ' modified';
            const oldContent = segment.old_content || '';
            const newContent = segment.new_content || '';
            
            if (oldContent && newContent) {
                content = `
                    <span class="old-content"><span class="diff-marker deleted-marker">-</span>${escapeHtml(oldContent)}</span>
                    <span class="new-content"><span class="diff-marker added-marker">+</span>${escapeHtml(newContent)}</span>
                `;
            } else if (oldContent) {
                content = `<span class="old-content"><span class="diff-marker deleted-marker">-</span>${escapeHtml(oldContent)}</span>`;
            } else if (newContent) {
                content = `<span class="new-content"><span class="diff-marker added-marker">+</span>${escapeHtml(newContent)}</span>`;
            }
        }
        
        html += `<div class="${className}">${content}</div>`;
    });
    
    DOM.unifiedDiffContent.innerHTML = html;
}

function renderSplitView(diffResult) {
    if (!diffResult || diffResult.length === 0) {
        DOM.splitLeftContent.innerHTML = '<div class="text-center text-muted py-5">未检测到差异</div>';
        DOM.splitRightContent.innerHTML = '<div class="text-center text-muted py-5">未检测到差异</div>';
        return;
    }
    
    let leftHtml = '';
    let rightHtml = '';
    
    diffResult.forEach((segment, index) => {
        const type = segment.type;
        
        if (type === 'unchanged') {
            const content = escapeHtml(segment.content || '');
            leftHtml += `<div class="diff-segment unchanged">${content}</div>`;
            rightHtml += `<div class="diff-segment unchanged">${content}</div>`;
        } else if (type === 'added') {
            const content = escapeHtml(segment.content || '');
            leftHtml += `<div class="diff-segment empty-line">（新增内容）</div>`;
            rightHtml += `<div class="diff-segment added">${content}</div>`;
        } else if (type === 'deleted') {
            const content = escapeHtml(segment.content || '');
            leftHtml += `<div class="diff-segment deleted">${content}</div>`;
            rightHtml += `<div class="diff-segment empty-line">（已删除）</div>`;
        } else if (type === 'modified') {
            const oldContent = escapeHtml(segment.old_content || '');
            const newContent = escapeHtml(segment.new_content || '');
            
            if (oldContent) {
                leftHtml += `<div class="diff-segment modified">${oldContent}</div>`;
            } else {
                leftHtml += `<div class="diff-segment empty-line">（新增内容）</div>`;
            }
            
            if (newContent) {
                rightHtml += `<div class="diff-segment modified">${newContent}</div>`;
            } else {
                rightHtml += `<div class="diff-segment empty-line">（已删除）</div>`;
            }
        }
    });
    
    DOM.splitLeftContent.innerHTML = leftHtml;
    DOM.splitRightContent.innerHTML = rightHtml;
}

function renderSentenceView(sentenceDiff) {
    if (!sentenceDiff || sentenceDiff.length === 0) {
        DOM.sentenceDiffContent.innerHTML = '<div class="text-center text-muted py-5">未检测到差异</div>';
        return;
    }
    
    let html = '';
    
    sentenceDiff.forEach((segment, index) => {
        const type = segment.type;
        let className = 'sentence-item';
        
        if (type === 'unchanged') {
            className += ' unchanged';
            const content = escapeHtml(segment.content || '');
            html += `<div class="${className}">${content}</div>`;
        } else if (type === 'added') {
            className += ' added';
            const content = escapeHtml(segment.content || '');
            html += `<div class="${className}"><span class="diff-marker added-marker">+</span>${content}</div>`;
        } else if (type === 'deleted') {
            className += ' deleted';
            const content = escapeHtml(segment.content || '');
            html += `<div class="${className}"><span class="diff-marker deleted-marker">-</span>${content}</div>`;
        } else if (type === 'modified') {
            className += ' modified';
            
            const inlineDiff = segment.inline_diff;
            let oldMarked = '';
            let newMarked = '';
            
            if (inlineDiff && inlineDiff.old_marked) {
                oldMarked = inlineDiff.old_marked.map(item => {
                    if (item[0] === 'deleted') {
                        return `<span class="inline-deleted">${escapeHtml(item[1])}</span>`;
                    }
                    return escapeHtml(item[1]);
                }).join('');
            } else {
                oldMarked = escapeHtml(segment.old_content || '');
            }
            
            if (inlineDiff && inlineDiff.new_marked) {
                newMarked = inlineDiff.new_marked.map(item => {
                    if (item[0] === 'added') {
                        return `<span class="inline-added">${escapeHtml(item[1])}</span>`;
                    }
                    return escapeHtml(item[1]);
                }).join('');
            } else {
                newMarked = escapeHtml(segment.new_content || '');
            }
            
            html += `<div class="${className}">`;
            if (oldMarked) {
                html += `<div class="mb-1"><span class="diff-marker deleted-marker">-</span>${oldMarked}</div>`;
            }
            if (newMarked) {
                html += `<div><span class="diff-marker added-marker">+</span>${newMarked}</div>`;
            }
            html += `</div>`;
        }
    });
    
    DOM.sentenceDiffContent.innerHTML = html;
}

function showError(message) {
    DOM.errorSection.classList.remove('d-none');
    DOM.errorMessage.textContent = message;
    DOM.uploadSection.classList.add('d-none');
    DOM.resultsSection.classList.add('d-none');
    DOM.loadingSection.classList.add('d-none');
}

function resetToUpload() {
    AppState.selectedFiles = { pdf1: null, pdf2: null };
    AppState.currentResult = null;
    AppState.reportDownloadUrl = null;
    
    clearFileDisplay(1);
    clearFileDisplay(2);
    
    DOM.uploadSection.classList.remove('d-none');
    DOM.resultsSection.classList.add('d-none');
    DOM.errorSection.classList.add('d-none');
    DOM.loadingSection.classList.add('d-none');
}

function downloadReport() {
    if (AppState.reportDownloadUrl) {
        window.location.href = AppState.reportDownloadUrl;
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function escapeHtml(text) {
    if (!text) return '';
    
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

document.addEventListener('DOMContentLoaded', init);
