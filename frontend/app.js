'use strict';

let pid = null;

const $ = id => document.getElementById(id);
const DEFAULT_API = 'https://api-gamemod.salehot.io.vn';

function apiBase() {
    return (
        $('api').value.trim() ||
        localStorage.getItem('gamemodApi') ||
        DEFAULT_API
    ).replace(/\/+$/, '');
}

$('api').value = localStorage.getItem('gamemodApi') || DEFAULT_API;

$('save').onclick = () => {
    const url = apiBase();

    try {
        const parsed = new URL(url);
        if (!['http:', 'https:'].includes(parsed.protocol)) {
            throw new Error('Giao thức URL không hợp lệ');
        }

        localStorage.setItem('gamemodApi', url);
        $('status').textContent = 'Đã lưu địa chỉ API: ' + url;
    } catch (e) {
        $('status').textContent = 'URL API không hợp lệ';
    }
};

async function call(path, options = {}) {
    let response;

    try {
        response = await fetch(apiBase() + path, options);
    } catch (e) {
        throw new Error('Không kết nối được API. Kiểm tra DNS, mạng và CORS.');
    }

    let data;
    try {
        data = await response.json();
    } catch {
        throw new Error('API trả về dữ liệu không hợp lệ (HTTP ' + response.status + ')');
    }

    if (!response.ok) {
        throw new Error(data.detail || response.statusText);
    }

    return data;
}

$('upload').onclick = async () => {
    try {
        const file = $('file').files[0];
        if (!file) throw new Error('Chọn file trước');

        $('status').textContent = 'Đang tải file lên...';

        const form = new FormData();
        form.append('file', file);

        const data = await call('/api/projects', {
            method: 'POST',
            body: form
        });

        pid = data.id;
        $('status').textContent = `Đã upload ${data.filename}`;
        $('analyze').disabled = false;
        $('translate').disabled = true;
        $('download').disabled = true;
        $('result').textContent = '';
    } catch (e) {
        $('status').textContent = e.message;
    }
};

$('analyze').onclick = async () => {
    try {
        $('result').textContent = 'Đang phân tích...';

        const data = await call(`/api/projects/${pid}/analyze`, {
            method: 'POST'
        });

        $('result').textContent = JSON.stringify(data, null, 2);
        $('translate').disabled = false;
        $('download').disabled = false;
    } catch (e) {
        $('result').textContent = e.message;
    }
};

$('translate').onclick = async () => {
    try {
        $('result').textContent = 'Đang dịch...';

        const data = await call(`/api/projects/${pid}/translate`, {
            method: 'POST'
        });

        $('result').textContent = JSON.stringify(data, null, 2);
    } catch (e) {
        $('result').textContent = e.message;
    }
};

$('download').onclick = () => {
    if (pid) {
        window.open(
            apiBase() + `/api/projects/${pid}/download`,
            '_blank'
        );
    }
};
