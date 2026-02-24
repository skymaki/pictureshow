const BASE_URL = '';  // 后端地址，默认当前域名
let categories = [], colors = [], specs = [];

// 初始化：加载所有档案数据并渲染各列表
async function loadAll() {
    await Promise.all([
        loadCategories().then(() => loadProducts()),
        loadColors(),
        loadSpecs()
    ]);
    // 填充商品表单的下拉框
    populateSelect('productCategory', categories);
    // 颜色是多选，用特殊方式填充
    const colorSelect = document.getElementById('productColors');
    colorSelect.innerHTML = colors.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
    populateSelect('productSpec', specs);
    // 填充分类筛选下拉
    let filterCat = document.getElementById('filterCategory');
    filterCat.innerHTML = '<option value="">全部分类</option>' + categories.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
}

// 通用 fetch 封装
async function api(url, options = {}) {
    const res = await fetch(BASE_URL + url, {
        headers: {'Content-Type': 'application/json'},
        ...options
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
}

// 商品管理
async function loadProducts() {
    const categoryId = document.getElementById('filterCategory').value;
    const search = document.getElementById('productSearch').value;
    let url = '/products?';
    if (categoryId) url += `category_id=${categoryId}&`;
    if (search) url += `name_like=${search}&`; // 需要后端支持 name 模糊搜索，暂未实现，此处忽略
    const products = await api(url);
    const tbody = document.querySelector('#productTable tbody');
    tbody.innerHTML = products.map(p => `
                <tr>
                    <td>${p.id}</td>
                    <td><img src="${p.image_url}" alt=""></td>
                    <td>${p.name}</td>
                    <td>${p.price || ''}</td>
                    <td>${p.category?.name || ''}</td>
                    <td>${p.colors ? p.colors.map(c => c.name).join(', ') : ''}</td>
                    <td>${p.spec ? p.spec.name + (p.spec.value ? ' ' + p.spec.value : '') : ''}</td>
                    <td>
                        <button class="btn btn-sm btn-warning action-btn" onclick="editProduct(${p.id})">编辑</button>
                        <button class="btn btn-sm btn-danger action-btn" onclick="deleteProduct(${p.id})">删除</button>
                    </td>
                </tr>
            `).join('');
}

function showProductModal(product = null) {
    try {
        console.log('showProductModal called', product);
        const form = document.getElementById('productForm');
        if (form) form.reset();

        // 设置基本字段
        const setVal = (id, val) => {
            const el = document.getElementById(id);
            if (el) el.value = val ?? '';
        };
        setVal('productId', product?.id);
        setVal('productName', product?.name);
        setVal('productDesc', product?.description);
        setVal('productPrice', product?.price);
        setVal('productCategory', product?.category_id);
        setVal('productSpec', product?.spec_id);

        // 处理颜色多选回显
        const colorSelect = document.getElementById('productColors');
        if (product?.colors) {
            const colorIds = product.colors.map(c => c.id);
            Array.from(colorSelect.options).forEach(opt => {
                opt.selected = colorIds.includes(parseInt(opt.value));
            });
        } else {
            // 新建商品：清空所有选中
            Array.from(colorSelect.options).forEach(opt => opt.selected = false);
        }
        // 处理图片列表
        if (product?.images && Array.isArray(product.images)) {
            imageItems = product.images.map(img => ({
                url: img.image_url,
                sort_order: img.sort_order,
                is_cover: img.is_cover
            }));
        } else {
            imageItems = [];
        }
        renderImageList();  // 渲染图片

        // 显示模态框
        const modalEl = document.getElementById('productModal');
        if (modalEl) new bootstrap.Modal(modalEl).show();
    } catch (e) {
        console.error('showProductModal error', e);
    }
}


// 分类管理 ========================================
// 显示分类模态框（新建或编辑）
function showCategoryModal(category = null) {
    document.getElementById('categoryForm').reset();
    document.getElementById('categoryId').value = category?.id || '';
    document.getElementById('categoryName').value = category?.name || '';
    document.getElementById('categoryDesc').value = category?.description || '';
    document.getElementById('categorySort').value = category?.sort_order || 0;
    new bootstrap.Modal(document.getElementById('categoryModal')).show();
}

// 保存分类
async function saveCategory() {
    const id = document.getElementById('categoryId').value;
    const data = {
        name: document.getElementById('categoryName').value,
        description: document.getElementById('categoryDesc').value,
        sort_order: parseInt(document.getElementById('categorySort').value) || 0
    };
    try {
        if (id) {
            await api(`/categories/${id}`, {method: 'PUT', body: JSON.stringify(data)});
        } else {
            await api('/categories/', {method: 'POST', body: JSON.stringify(data)});
        }
        bootstrap.Modal.getInstance(document.getElementById('categoryModal')).hide();
        loadCategories(); // 刷新分类列表
    } catch (error) {
        alert('保存失败：' + error.message);
    }
}

// 编辑分类（根据ID获取数据后打开模态框）
async function editCategory(id) {
    const category = await api(`/categories/${id}`);
    showCategoryModal(category);
}

// 删除分类
async function deleteCategory(id) {
    if (!confirm('确定删除该分类吗？')) return;
    try {
        await api(`/categories/${id}`, {method: 'DELETE'});
        loadCategories(); // 刷新列表
    } catch (error) {
        alert('删除失败：' + error.message);
    }
}

// 颜色管理 ========================================
function showColorModal(color = null) {
    document.getElementById('colorForm').reset();
    document.getElementById('colorId').value = color?.id || '';
    document.getElementById('colorName').value = color?.name || '';
    document.getElementById('colorCode').value = color?.code || '';
    document.getElementById('colorSort').value = color?.sort_order || 0;
    new bootstrap.Modal(document.getElementById('colorModal')).show();
}

async function saveColor() {
    const id = document.getElementById('colorId').value;
    const data = {
        name: document.getElementById('colorName').value,
        code: document.getElementById('colorCode').value,
        sort_order: parseInt(document.getElementById('colorSort').value) || 0
    };
    try {
        if (id) {
            await api(`/colors/${id}`, {method: 'PUT', body: JSON.stringify(data)});
        } else {
            await api('/colors/', {method: 'POST', body: JSON.stringify(data)});
        }
        bootstrap.Modal.getInstance(document.getElementById('colorModal')).hide();
        loadColors(); // 刷新颜色列表
    } catch (error) {
        alert('保存失败：' + error.message);
    }
}

async function editColor(id) {
    const color = await api(`/colors/${id}`);
    showColorModal(color);
}

async function deleteColor(id) {
    if (!confirm('确定删除该颜色吗？')) return;
    try {
        await api(`/colors/${id}`, {method: 'DELETE'});
        loadColors();
    } catch (error) {
        alert('删除失败：' + error.message);
    }
}

// 规格管理 ========================================
function showSpecModal(spec = null) {
    document.getElementById('specForm').reset();
    document.getElementById('specId').value = spec?.id || '';
    document.getElementById('specName').value = spec?.name || '';
    document.getElementById('specValue').value = spec?.value || '';
    document.getElementById('specSort').value = spec?.sort_order || 0;
    new bootstrap.Modal(document.getElementById('specModal')).show();
}

async function saveSpec() {
    const id = document.getElementById('specId').value;
    const data = {
        name: document.getElementById('specName').value,
        value: document.getElementById('specValue').value,
        sort_order: parseInt(document.getElementById('specSort').value) || 0
    };
    try {
        if (id) {
            await api(`/specifications/${id}`, {method: 'PUT', body: JSON.stringify(data)});
        } else {
            await api('/specifications/', {method: 'POST', body: JSON.stringify(data)});
        }
        bootstrap.Modal.getInstance(document.getElementById('specModal')).hide();
        loadSpecs(); // 刷新规格列表
    } catch (error) {
        alert('保存失败：' + error.message);
    }
}

async function editSpec(id) {
    const spec = await api(`/specifications/${id}`);
    showSpecModal(spec);
}

async function deleteSpec(id) {
    if (!confirm('确定删除该规格吗？')) return;
    try {
        await api(`/specifications/${id}`, {method: 'DELETE'});
        loadSpecs();
    } catch (error) {
        alert('删除失败：' + error.message);
    }
}

async function saveProduct() {
    const categoryId = document.getElementById('productCategory').value;
    if (!categoryId) {
        alert('请选择商品分类');
        return;
    }
    if (imageItems.length === 0) {
        alert('至少需要一张商品图片');
        return;
    }

    // 获取颜色多选值
    const colorSelect = document.getElementById('productColors');
    const selectedColors = Array.from(colorSelect.selectedOptions).map(opt => parseInt(opt.value));

    // 确定主图 URL：取封面，无封面则取第一张
    const coverImage = imageItems.find(item => item.is_cover) || imageItems[0];
    const mainImageUrl = coverImage.url;

    const id = document.getElementById('productId').value;
    const data = {
        name: document.getElementById('productName').value,
        description: document.getElementById('productDesc').value,
        image_url: mainImageUrl,
        price: parseFloat(document.getElementById('productPrice').value) || null,
        category_id: parseInt(categoryId) || null,
        color_ids: selectedColors,
        spec_id: parseInt(document.getElementById('productSpec').value) || null,
        images: imageItems.map((item, index) => ({
            image_url: item.url,
            sort_order: item.sort_order,
            is_cover: item.is_cover
        }))
    };

    try {
        if (id) {
            await api(`/products/${id}`, {method: 'PUT', body: JSON.stringify(data)});
        } else {
            await api('/products/', {method: 'POST', body: JSON.stringify(data)});
        }
        bootstrap.Modal.getInstance(document.getElementById('productModal')).hide();
        loadProducts(); // 刷新商品列表
    } catch (error) {
        alert('保存失败：' + error.message);
    }
}

async function editProduct(id) {
    const product = await api(`/products/${id}`);
    showProductModal(product);
}

async function deleteProduct(id) {
    if (confirm('确定删除？')) {
        await api(`/products/${id}`, {method: 'DELETE'});
        loadProducts();
    }
}

// 存储图片列表的数组（每个元素包含 url, sort_order, is_cover）
let imageItems = [];

// 批量上传图片
async function uploadMultiImages() {
    const fileInput = document.getElementById('productImageFile');
    const files = fileInput.files;
    if (files.length === 0) {
        alert('请选择至少一张图片');
        return;
    }

    const statusDiv = document.getElementById('uploadStatus');
    const uploadBtn = document.getElementById('uploadMultiBtn');
    statusDiv.innerText = '上传中...';
    uploadBtn.disabled = true;

    try {
        // 逐个上传（也可以并行，但简单起见串行）
        for (let i = 0; i < files.length; i++) {
            const file = files[i];
            const formData = new FormData();
            formData.append('file', file);
            const response = await fetch('/upload', {method: 'POST', body: formData});
            if (!response.ok) throw new Error(`上传失败: ${file.name}`);
            const data = await response.json();
            // 添加到图片列表，默认排序为当前最大+1，不是封面
            const newItem = {
                url: data.url,
                sort_order: imageItems.length,  // 临时排序，后面可以调整
                is_cover: imageItems.length === 0 // 第一张默认设为封面
            };
            imageItems.push(newItem);
        }
        renderImageList();
        statusDiv.innerText = '上传完成';
    } catch (error) {
        console.error(error);
        statusDiv.innerText = '上传失败，请重试';
    } finally {
        uploadBtn.disabled = false;
        fileInput.value = ''; // 清空选择
    }
}

// 渲染图片列表
function renderImageList() {
    const container = document.getElementById('imageList');
    if (!container) return;
    container.innerHTML = '';
    imageItems.sort((a, b) => a.sort_order - b.sort_order);
    imageItems.forEach((item, index) => {
        const col = document.createElement('div');
        col.className = 'col-6 col-md-4';
        col.innerHTML = `
            <div class="card h-100">
                <img src="${item.url}" class="card-img-top" style="height:120px; object-fit:cover;">
                <div class="card-body p-2">
                    <div class="d-flex justify-content-between">
                        <span>${item.sort_order}</span>
                        <div>
                            <button class="btn btn-sm btn-outline-primary" onclick="moveImage(${index},'up')">↑</button>
                            <button class="btn btn-sm btn-outline-primary" onclick="moveImage(${index},'down')">↓</button>
                        </div>
                    </div>
                    <div class="form-check">
                        <input class="form-check-input" type="radio" name="coverRadio" ${item.is_cover ? 'checked' : ''} onchange="setCover(${index})">
                        <label class="form-check-label">封面</label>
                    </div>
                    <button class="btn btn-sm btn-danger mt-1" onclick="removeImage(${index})">删除</button>
                </div>
            </div>
        `;
        container.appendChild(col);
    });
}


// 移动图片顺序
function moveImage(index, direction) {
    if (direction === 'up' && index > 0) {
        [imageItems[index].sort_order, imageItems[index - 1].sort_order] = [imageItems[index - 1].sort_order, imageItems[index].sort_order];
    } else if (direction === 'down' && index < imageItems.length - 1) {
        [imageItems[index].sort_order, imageItems[index + 1].sort_order] = [imageItems[index + 1].sort_order, imageItems[index].sort_order];
    }
    // 重新排序
    imageItems.sort((a, b) => a.sort_order - b.sort_order);
    // 重新渲染
    renderImageList();
}

// 设置封面
function setCover(index) {
    imageItems.forEach((item, i) => {
        item.is_cover = (i === index);
    });
    renderImageList();
}

// 删除图片
function removeImage(index) {
    imageItems.splice(index, 1);
    // 如果删除了封面，需要将第一张设为封面
    if (!imageItems.some(item => item.is_cover) && imageItems.length > 0) {
        imageItems[0].is_cover = true;
    }
    renderImageList();
}

// 重置图片列表（用于打开模态框时清空）
function resetImageList() {
    imageItems = [];
    renderImageList();
}

// 分类管理
async function loadCategories() {
    categories = await api('/categories');
    const tbody = document.querySelector('#categoryTable tbody');
    tbody.innerHTML = categories.map(c => `
                <tr>
                    <td>${c.id}</td>
                    <td>${c.name}</td>
                    <td>${c.description || ''}</td>
                    <td>${c.sort_order}</td>
                    <td>
                        <button class="btn btn-sm btn-warning" onclick="editCategory(${c.id})">编辑</button>
                        <button class="btn btn-sm btn-danger" onclick="deleteCategory(${c.id})">删除</button>
                    </td>
                </tr>
            `).join('');
}

// 颜色管理
async function loadColors() {
    colors = await api('/colors/');
    const tbody = document.querySelector('#colorTable tbody');
    tbody.innerHTML = colors.map(c => `
        <tr>
            <td>${c.id}</td>
            <td>${c.name}</td>
            <td style="background:${c.code || '#ffffff'}; color:${c.code ? '#000' : '#666'};">${c.code || ''}</td>
            <td>${c.sort_order}</td>
            <td>
                <button class="btn btn-sm btn-warning action-btn" onclick="editColor(${c.id})">编辑</button>
                <button class="btn btn-sm btn-danger action-btn" onclick="deleteColor(${c.id})">删除</button>
            </td>
        </tr>
    `).join('');
}

// 规格管理
async function loadSpecs() {
    specs = await api('/specifications/');
    const tbody = document.querySelector('#specTable tbody');
    tbody.innerHTML = specs.map(s => `
        <tr>
            <td>${s.id}</td>
            <td>${s.name}</td>
            <td>${s.value || ''}</td>
            <td>${s.sort_order}</td>
            <td>
                <button class="btn btn-sm btn-warning action-btn" onclick="editSpec(${s.id})">编辑</button>
                <button class="btn btn-sm btn-danger action-btn" onclick="deleteSpec(${s.id})">删除</button>
            </td>
        </tr>
    `).join('');
}

// 上传商品图片
async function uploadProductImage() {
    const fileInput = document.getElementById('productImageFile');
    const file = fileInput.files[0];
    if (!file) {
        alert('请先选择图片文件');
        return;
    }
    const formData = new FormData();
    formData.append('file', file);

    const statusDiv = document.getElementById('uploadStatus');
    const uploadBtn = document.getElementById('uploadBtn');
    const previewImg = document.getElementById('imagePreview');

    statusDiv.innerText = '上传中...';
    uploadBtn.disabled = true;

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        if (!response.ok) throw new Error('上传失败');
        const data = await response.json();
        // data.url 例如 "/static/images/xxx.jpg"
        document.getElementById('productImage').value = data.url;
        statusDiv.innerText = '上传成功！';
        // 显示预览
        previewImg.src = data.url;
        previewImg.style.display = 'block';
    } catch (error) {
        console.error(error);
        statusDiv.innerText = '上传失败，请重试';
    } finally {
        uploadBtn.disabled = false;
    }
}

// 辅助函数：填充下拉框
function populateSelect(selectId, items, valueKey = 'id', textKey = 'name') {
    const select = document.getElementById(selectId);
    select.innerHTML = '<option value="">请选择</option>' + items.map(i => `<option value="${i[valueKey]}">${i[textKey]}</option>`).join('');
}


// 初始化
loadAll();

// 搜索防抖
document.getElementById('productSearch').addEventListener('input', function () {
    clearTimeout(window.searchTimer);
    window.searchTimer = setTimeout(loadProducts, 300);
});