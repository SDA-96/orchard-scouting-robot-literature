(() => {
  "use strict";

  const data = window.ORCHARD_RESULTS;
  const SVG_NS = "http://www.w3.org/2000/svg";
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  const integerFormatter = new Intl.NumberFormat("zh-CN", { maximumFractionDigits: 0 });
  const oneDecimalFormatter = new Intl.NumberFormat("zh-CN", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const twoDecimalFormatter = new Intl.NumberFormat("zh-CN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

  const fmtInt = (value) => integerFormatter.format(Number(value));
  const fmt1 = (value) => oneDecimalFormatter.format(Number(value));
  const fmt2 = (value) => twoDecimalFormatter.format(Number(value));
  const pct1 = (share) => `${(Number(share) * 100).toFixed(1)}%`;
  const pct2 = (share) => `${(Number(share) * 100).toFixed(2)}%`;
  const clamp = (value, low, high) => Math.min(high, Math.max(low, value));

  if (!data) {
    document.body.insertAdjacentHTML(
      "afterbegin",
      '<div class="noscript-note">未找到分析结果数据。请先运行 <code>python analysis/analyze_minneapple.py</code> 生成 <code>analysis/results-data.js</code>。</div>'
    );
    return;
  }

  function setText(id, value) {
    const node = document.getElementById(id);
    if (node) node.textContent = value;
  }

  function svgElement(tag, attributes = {}, text = null) {
    const element = document.createElementNS(SVG_NS, tag);
    Object.entries(attributes).forEach(([key, value]) => {
      if (value !== null && value !== undefined) element.setAttribute(key, String(value));
    });
    if (text !== null) element.textContent = text;
    return element;
  }

  function niceStep(rawStep) {
    if (!Number.isFinite(rawStep) || rawStep <= 0) return 1;
    const exponent = Math.floor(Math.log10(rawStep));
    const fraction = rawStep / 10 ** exponent;
    let niceFraction;
    if (fraction <= 1) niceFraction = 1;
    else if (fraction <= 2) niceFraction = 2;
    else if (fraction <= 5) niceFraction = 5;
    else niceFraction = 10;
    return niceFraction * 10 ** exponent;
  }

  // Tooltip handling
  const tooltip = document.getElementById("chart-tooltip");
  function showTooltip(event, html) {
    if (!tooltip) return;
    tooltip.innerHTML = html;
    tooltip.classList.add("visible");
    tooltip.setAttribute("aria-hidden", "false");

    let clientX = event.clientX;
    let clientY = event.clientY;
    if (!Number.isFinite(clientX) || !Number.isFinite(clientY)) {
      const target = event.currentTarget || event.target;
      const rect = target.getBoundingClientRect();
      clientX = rect.right;
      clientY = rect.top + rect.height / 2;
    }

    const rect = tooltip.getBoundingClientRect();
    const x = clamp(clientX + 14, 10, window.innerWidth - rect.width - 10);
    const y = clamp(clientY + 14, 10, window.innerHeight - rect.height - 10);
    tooltip.style.left = `${x}px`;
    tooltip.style.top = `${y}px`;
  }

  function hideTooltip() {
    if (!tooltip) return;
    tooltip.classList.remove("visible");
    tooltip.setAttribute("aria-hidden", "true");
  }

  function attachTooltip(element, htmlProvider) {
    element.addEventListener("pointermove", (event) => showTooltip(event, htmlProvider()));
    element.addEventListener("pointerleave", hideTooltip);
    element.addEventListener("focus", (event) => showTooltip(event, htmlProvider()));
    element.addEventListener("blur", hideTooltip);
  }

  function populateStaticContent() {
    const summary = data.summary;
    const quality = data.quality;
    const instances = summary.instances_per_image;
    const width = summary.width_px;
    const height = summary.height_px;
    const area = summary.area_px2;

    const smallClass = data.size_classes.find((item) => item.key === "small");
    const threshold50 = data.area_thresholds.find((item) => item.threshold_area === 2500);
    const threshold40 = data.area_thresholds.find((item) => item.threshold_area === 1600);

    setText("hero-images", fmtInt(quality.unique_images));
    setText("hero-boxes", fmtInt(quality.valid_boxes));
    setText("stat-mean", fmt1(instances.mean));
    setText("stat-small-share", pct1(smallClass.share));
    setText("stat-area-ratio", `${summary.mean_area_percent_of_image.toFixed(3)}%`);

    setText("finding-mean", fmt1(instances.mean));
    setText("finding-median", fmt1(instances.median));
    setText("finding-range", `${fmtInt(instances.min)}–${fmtInt(instances.max)}`);
    setText("finding-p95", fmt1(instances.p95));
    setText("finding-std", fmt1(instances.std_sample));
    setText("finding-small", pct1(smallClass.share));
    setText("finding-50", pct1(threshold50.below_share));
    setText("finding-area", fmt1(area.mean));
    setText("finding-ratio", `${summary.mean_area_percent_of_image.toFixed(4)}%`);
    setText("finding-median-w", fmtInt(width.median));
    setText("finding-median-h", fmtInt(height.median));
    setText("finding-rho", data.density_analysis.spearman_count_vs_mean_area.toFixed(3));
    setText("finding-pearson", data.density_analysis.pearson_count_vs_mean_area.toFixed(3));

    setText("density-spearman", data.density_analysis.spearman_count_vs_mean_area.toFixed(3));
    setText("density-pearson", data.density_analysis.pearson_count_vs_mean_area.toFixed(3));

    setText("paper-subset-images", fmtInt(quality.unique_images));
    setText("paper-subset-boxes", fmtInt(quality.valid_boxes));
    setText("paper-subset-range", `${fmtInt(instances.min)}–${fmtInt(instances.max)}`);
    setText("paper-subset-mean", fmt1(instances.mean));
    setText("paper-subset-area-ratio", `${summary.mean_area_percent_of_image.toFixed(3)}%`);

    setText("quality-valid", fmtInt(quality.valid_boxes));
    setText("quality-images", fmtInt(quality.unique_images));
    setText("quality-duplicates", fmtInt(quality.duplicate_boxes_excluded));
    setText("quality-oob", fmtInt(quality.out_of_bounds_excluded));
    setText("quality-excluded", fmtInt(quality.total_excluded_rows));
    setText("quality-hash", quality.input_sha256.slice(0, 16));
    setText("generated-at", String(data.meta.generated_at).slice(0, 10));

    const title = document.querySelector(".hero h1");
    if (title && threshold40) title.setAttribute("data-threshold-context", pct1(threshold40.below_share));

    populateSizeClasses();
    populateDensityTable();
    populateTopImages();
  }

  function populateSizeClasses() {
    const container = document.getElementById("size-class-list");
    if (!container) return;
    container.innerHTML = "";
    data.size_classes.forEach((item) => {
      const row = document.createElement("div");
      row.className = "size-class-item";

      const label = document.createElement("span");
      label.className = "size-label";
      label.textContent = `${item.label} · ${item.criterion}`;

      const count = document.createElement("span");
      count.className = "size-count";
      count.textContent = `${fmtInt(item.count)} 个（${pct2(item.share)}）`;

      const track = document.createElement("div");
      track.className = "size-class-track";
      const fill = document.createElement("div");
      fill.className = `size-class-fill ${item.key}`;
      fill.style.width = `${Math.min(100, item.share * 100)}%`;
      track.appendChild(fill);

      row.append(label, count, track);
      container.appendChild(row);
    });
  }

  function populateDensityTable() {
    const body = document.getElementById("density-table-body");
    if (!body) return;
    body.innerHTML = "";
    data.density_analysis.groups.forEach((group) => {
      const row = document.createElement("tr");
      const nameCell = document.createElement("td");
      nameCell.textContent = group.label.replace("（前 1/3）", "").replace("（中 1/3）", "").replace("（后 1/3）", "");

      const rangeCell = document.createElement("td");
      rangeCell.textContent = `${fmtInt(group.count_min)}–${fmtInt(group.count_max)}`;

      const areaCell = document.createElement("td");
      areaCell.className = "num";
      areaCell.textContent = `${fmt1(group.mean_of_image_mean_area)} px²`;

      row.append(nameCell, rangeCell, areaCell);
      body.appendChild(row);
    });
  }

  function populateTopImages() {
    const list = document.getElementById("top-image-list");
    if (!list) return;
    list.innerHTML = "";
    data.top_images.slice(0, 5).forEach((item) => {
      const li = document.createElement("li");
      const name = document.createElement("span");
      name.className = "top-image-name";
      name.textContent = item.image;
      name.title = item.image;
      const count = document.createElement("span");
      count.className = "top-image-count";
      count.textContent = `${fmtInt(item.count)} 个`;
      li.append(name, count);
      list.appendChild(li);
    });
  }

  // Histogram
  const metricColors = {
    instances: "#d05c4c",
    width_px: "#2d6650",
    height_px: "#5c9478",
    area_px2: "#c28a2c",
  };
  let activeHistogramMetric = "instances";

  function histogramMeta(metric) {
    const summary = data.summary;
    if (metric === "instances") {
      const s = summary.instances_per_image;
      return `n = ${fmtInt(s.n)} 张图像 · 均值 ${fmt1(s.mean)} · 中位数 ${fmt1(s.median)} · P95 ${fmt1(s.p95)} · 最大值 ${fmtInt(s.max)}`;
    }
    const s = summary[metric];
    const unit = metric === "area_px2" ? "px²" : "px";
    return `n = ${fmtInt(s.n)} 个边界框 · 均值 ${fmt1(s.mean)} ${unit} · 中位数 ${fmt1(s.median)} ${unit} · P95 ${fmt1(s.p95)} ${unit}`;
  }

  function renderHistogram(metric) {
    const histogram = data.histograms[metric];
    const container = document.getElementById("histogram-chart");
    if (!histogram || !container) return;
    activeHistogramMetric = metric;

    $$("#histogram-tabs button").forEach((button) => {
      button.setAttribute("aria-selected", button.dataset.metric === metric ? "true" : "false");
    });

    setText("histogram-title", histogram.title);
    setText("histogram-meta", histogramMeta(metric));
    container.innerHTML = "";

    const bins = histogram.bins;
    const width = 760;
    const height = 360;
    const margin = { top: 24, right: 18, bottom: 54, left: 58 };
    const plotWidth = width - margin.left - margin.right;
    const plotHeight = height - margin.top - margin.bottom;
    const maxCount = Math.max(...bins.map((bin) => bin.count), 1);
    const step = niceStep(maxCount / 4);
    const maxY = Math.ceil(maxCount / step) * step;
    const tickCount = Math.max(1, Math.round(maxY / step));
    const yScale = (value) => margin.top + plotHeight * (1 - value / maxY);

    const svg = svgElement("svg", {
      viewBox: `0 0 ${width} ${height}`,
      role: "img",
      "aria-label": `${histogram.title}分布直方图，共 ${bins.length} 个分组`,
    });

    for (let tick = 0; tick <= tickCount; tick += 1) {
      const value = tick * step;
      const y = yScale(value);
      svg.appendChild(svgElement("line", {
        class: "grid-line",
        x1: margin.left,
        x2: margin.left + plotWidth,
        y1: y,
        y2: y,
      }));
      svg.appendChild(svgElement("text", {
        class: "axis-label",
        x: margin.left - 10,
        y: y + 4,
        "text-anchor": "end",
      }, fmtInt(value)));
    }

    svg.appendChild(svgElement("line", {
      class: "axis-line",
      x1: margin.left,
      x2: margin.left,
      y1: margin.top,
      y2: margin.top + plotHeight,
    }));
    svg.appendChild(svgElement("line", {
      class: "axis-line",
      x1: margin.left,
      x2: margin.left + plotWidth,
      y1: margin.top + plotHeight,
      y2: margin.top + plotHeight,
    }));

    const slotWidth = plotWidth / bins.length;
    const barWidth = Math.min(46, slotWidth * 0.68);
    bins.forEach((bin, index) => {
      const x = margin.left + index * slotWidth + (slotWidth - barWidth) / 2;
      const y = yScale(bin.count);
      const barHeight = Math.max(0, margin.top + plotHeight - y);
      const fill = metricColors[metric] || "#2d6650";

      const bar = svgElement("rect", {
        class: "bar",
        x,
        y,
        width: barWidth,
        height: barHeight,
        rx: Math.min(6, barWidth / 2),
        fill,
        opacity: 0.88,
        tabindex: 0,
        role: "img",
        "aria-label": `${bin.label}: ${fmtInt(bin.count)}，占 ${pct1(bin.share)}`,
      });
      attachTooltip(
        bar,
        () => `<strong>${histogram.title} ${bin.label}</strong><br>数量：${fmtInt(bin.count)} ${histogram.y_unit}<br>占比：${pct2(bin.share)}`
      );
      svg.appendChild(bar);

      svg.appendChild(svgElement("text", {
        class: "axis-label",
        x: margin.left + index * slotWidth + slotWidth / 2,
        y: margin.top + plotHeight + 21,
        "text-anchor": "middle",
      }, bin.label));
    });

    svg.appendChild(svgElement("text", {
      class: "axis-title",
      x: margin.left + plotWidth / 2,
      y: height - 10,
      "text-anchor": "middle",
    }, `${histogram.title}（${histogram.x_unit}）`));

    svg.appendChild(svgElement("text", {
      class: "axis-title",
      x: 15,
      y: margin.top + plotHeight / 2,
      transform: `rotate(-90 15 ${margin.top + plotHeight / 2})`,
      "text-anchor": "middle",
    }, histogram.y_unit));

    container.appendChild(svg);
    renderHistogramTable(bins);
  }

  function renderHistogramTable(bins) {
    const container = document.getElementById("histogram-table");
    if (!container) return;
    container.innerHTML = "";
    const table = document.createElement("table");
    const thead = document.createElement("thead");
    thead.innerHTML = "<tr><th>区间</th><th class=\"num\">数量</th><th class=\"num\">占比</th></tr>";
    const tbody = document.createElement("tbody");
    bins.forEach((bin) => {
      const row = document.createElement("tr");
      const labelCell = document.createElement("td");
      labelCell.textContent = bin.label;
      const countCell = document.createElement("td");
      countCell.className = "num";
      countCell.textContent = fmtInt(bin.count);
      const shareCell = document.createElement("td");
      shareCell.className = "num";
      shareCell.textContent = pct2(bin.share);
      row.append(labelCell, countCell, shareCell);
      tbody.appendChild(row);
    });
    table.append(thead, tbody);
    container.appendChild(table);
  }

  // Area threshold filter
  function renderThreshold(threshold) {
    const value = clamp(Math.round(Number(threshold)), 0, 5000);
    const slider = document.getElementById("threshold-slider");
    const sortedAreas = data.area_values_sorted || [];
    if (!sortedAreas.length) return;
    let low = 0;
    let high = sortedAreas.length;
    while (low < high) {
      const middle = Math.floor((low + high) / 2);
      if (sortedAreas[middle] < value) low = middle + 1;
      else high = middle;
    }
    const keptCount = sortedAreas.length - low;
    const removedCount = low;
    const entry = {
      kept_count: keptCount,
      kept_share: keptCount / sortedAreas.length,
      removed_count: removedCount,
      removed_share: removedCount / sortedAreas.length,
    };

    if (slider && Number(slider.value) !== value) slider.value = String(value);
    setText("threshold-value", `${fmtInt(value)} px²`);
    setText("threshold-kept", fmtInt(entry.kept_count));
    setText("threshold-kept-share", pct1(entry.kept_share));
    setText("threshold-removed", fmtInt(entry.removed_count));
    setText("threshold-removed-share", pct1(entry.removed_share));

    const keptBar = document.getElementById("threshold-kept-bar");
    const removedBar = document.getElementById("threshold-removed-bar");
    if (keptBar) keptBar.style.width = `${entry.kept_share * 100}%`;
    if (removedBar) removedBar.style.width = `${entry.removed_share * 100}%`;

    const caption = document.getElementById("threshold-caption");
    if (caption) {
      if (value === 0) {
        caption.textContent = `当前展示全部 ${fmtInt(entry.kept_count)} 个边界框。拖动滑块可观察极小目标在不同面积门槛下的占比变化。`;
      } else {
        const sizeHint = value === 1024 ? "（32×32）" : value === 1600 ? "（40×40）" : value === 2500 ? "（50×50）" : "";
        caption.textContent = `阈值 ${fmtInt(value)} px²${sizeHint}：保留面积大于等于该阈值的 ${fmtInt(entry.kept_count)} 个框（${pct1(entry.kept_share)}），筛除 ${fmtInt(entry.removed_count)} 个（${pct1(entry.removed_share)}）。`;
      }
    }

    $$(".threshold-presets .preset").forEach((button) => {
      button.classList.toggle("active", Number(button.dataset.threshold) === value);
    });
  }

  // Scatter plot: image count vs mean box area
  function densityGroupIndexMap() {
    const sorted = [...data.per_image].sort((a, b) => a.count - b.count || a.image.localeCompare(b.image));
    const n = sorted.length;
    const map = new Map();
    sorted.forEach((item, index) => {
      map.set(item.image, index < Math.floor(n / 3) ? 0 : index < Math.floor((2 * n) / 3) ? 1 : 2);
    });
    return map;
  }

  function renderScatter() {
    const container = document.getElementById("scatter-chart");
    if (!container) return;
    container.innerHTML = "";

    const points = data.per_image;
    const groupMap = densityGroupIndexMap();
    const groupLabels = ["低密度组", "中密度组", "高密度组"];
    const groupColors = ["#3d7c61", "#c28a2c", "#d05c4c"];

    const width = 760;
    const height = 372;
    const margin = { top: 24, right: 24, bottom: 56, left: 66 };
    const plotWidth = width - margin.left - margin.right;
    const plotHeight = height - margin.top - margin.bottom;

    const countMax = Math.max(...points.map((item) => item.count), 1);
    const xMax = Math.ceil((countMax + 4) / 20) * 20;
    const xTicks = [];
    for (let value = 0; value <= xMax; value += 20) xTicks.push(value);

    const minArea = Math.min(...points.map((item) => item.mean_area));
    const maxArea = Math.max(...points.map((item) => item.mean_area));
    const yStep = niceStep((maxArea - minArea) / 4 || 100);
    const yMin = Math.max(0, Math.floor((minArea - yStep) / yStep) * yStep);
    const yMax = Math.ceil((maxArea + yStep) / yStep) * yStep;
    const yTicks = [];
    for (let value = yMin; value <= yMax + 1e-6; value += yStep) yTicks.push(value);

    const xScale = (value) => margin.left + (value / xMax) * plotWidth;
    const yScale = (value) => margin.top + plotHeight * (1 - (value - yMin) / (yMax - yMin));

    const svg = svgElement("svg", {
      viewBox: `0 0 ${width} ${height}`,
      role: "img",
      "aria-label": "散点图：每张图像的果实实例数与单图平均框面积",
    });

    yTicks.forEach((value) => {
      const y = yScale(value);
      svg.appendChild(svgElement("line", {
        class: "grid-line",
        x1: margin.left,
        x2: margin.left + plotWidth,
        y1: y,
        y2: y,
      }));
      svg.appendChild(svgElement("text", {
        class: "axis-label",
        x: margin.left - 10,
        y: y + 4,
        "text-anchor": "end",
      }, fmtInt(value)));
    });

    xTicks.forEach((value, index) => {
      const x = xScale(value);
      if (index > 0) {
        svg.appendChild(svgElement("line", {
          class: "grid-line",
          x1: x,
          x2: x,
          y1: margin.top,
          y2: margin.top + plotHeight,
          opacity: 0.55,
        }));
      }
      svg.appendChild(svgElement("text", {
        class: "axis-label",
        x,
        y: margin.top + plotHeight + 21,
        "text-anchor": "middle",
      }, fmtInt(value)));
    });

    svg.appendChild(svgElement("line", {
      class: "axis-line",
      x1: margin.left,
      x2: margin.left,
      y1: margin.top,
      y2: margin.top + plotHeight,
    }));
    svg.appendChild(svgElement("line", {
      class: "axis-line",
      x1: margin.left,
      x2: margin.left + plotWidth,
      y1: margin.top + plotHeight,
      y2: margin.top + plotHeight,
    }));

    // Draw points ordered by density group for a clear legend mapping.
    const orderedPoints = [...points].sort((a, b) => {
      const ga = groupMap.get(a.image) || 0;
      const gb = groupMap.get(b.image) || 0;
      return ga - gb || a.count - b.count || a.image.localeCompare(b.image);
    });

    orderedPoints.forEach((item) => {
      const groupIndex = groupMap.get(item.image) || 0;
      const cx = xScale(item.count);
      const cy = yScale(item.mean_area);
      const point = svgElement("circle", {
        class: "scatter-point",
        cx,
        cy,
        r: 4.2,
        fill: groupColors[groupIndex],
        opacity: 0.72,
        tabindex: 0,
        role: "img",
        "aria-label": `${item.image}: ${item.count} 个实例，平均框面积 ${fmt1(item.mean_area)} px²`,
      });
      attachTooltip(
        point,
        () => `<strong>${item.image}</strong><br>实例数：${fmtInt(item.count)} 个<br>平均框面积：${fmt1(item.mean_area)} px²<br>中位框面积：${fmt1(item.median_area)} px²<br>分组：${groupLabels[groupIndex]}`
      );
      svg.appendChild(point);
    });

    const rho = data.density_analysis.spearman_count_vs_mean_area;
    svg.appendChild(svgElement("text", {
      class: "annotation-label",
      x: margin.left + plotWidth - 4,
      y: margin.top + 15,
      "text-anchor": "end",
    }, `Spearman ρ = ${rho.toFixed(3)}`));

    svg.appendChild(svgElement("text", {
      class: "axis-title",
      x: margin.left + plotWidth / 2,
      y: height - 10,
      "text-anchor": "middle",
    }, "每图实例数（个）"));

    svg.appendChild(svgElement("text", {
      class: "axis-title",
      x: 17,
      y: margin.top + plotHeight / 2,
      transform: `rotate(-90 17 ${margin.top + plotHeight / 2})`,
      "text-anchor": "middle",
    }, "单图平均框面积（px²）"));

    container.appendChild(svg);

    const r = data.density_analysis.pearson_count_vs_mean_area;
    setText(
      "scatter-meta",
      `n = ${fmtInt(points.length)} 张图像 · Spearman ρ = ${rho.toFixed(3)} · Pearson r = ${r.toFixed(3)} · 点越靠右表示实例数越多，越靠上表示平均框面积越大`
    );
  }

  // Image table
  let sortMode = "count_desc";
  const searchInput = document.getElementById("image-search");
  const sortSelect = document.getElementById("image-sort");

  function renderImageTable() {
    const body = document.getElementById("image-table-body");
    const countNode = document.getElementById("image-table-count");
    if (!body) return;

    const keyword = (searchInput?.value || "").trim().toLowerCase();
    let rows = data.per_image.filter((item) => item.image.toLowerCase().includes(keyword));

    const sorters = {
      count_desc: (a, b) => b.count - a.count || a.image.localeCompare(b.image),
      count_asc: (a, b) => a.count - b.count || a.image.localeCompare(b.image),
      area_desc: (a, b) => b.mean_area - a.mean_area || a.image.localeCompare(b.image),
      area_asc: (a, b) => a.mean_area - b.mean_area || a.image.localeCompare(b.image),
      name_asc: (a, b) => a.image.localeCompare(b.image),
    };
    rows = [...rows].sort(sorters[sortMode] || sorters.count_desc);

    body.innerHTML = "";
    if (!rows.length) {
      const emptyRow = document.createElement("tr");
      emptyRow.className = "empty-row";
      const cell = document.createElement("td");
      cell.colSpan = 5;
      cell.textContent = "没有匹配的图像文件名，请尝试其他关键词。";
      emptyRow.appendChild(cell);
      body.appendChild(emptyRow);
    } else {
      const fragment = document.createDocumentFragment();
      rows.forEach((item) => {
        const row = document.createElement("tr");
        const nameCell = document.createElement("td");
        nameCell.textContent = item.image;
        const countCell = document.createElement("td");
        countCell.className = "num";
        countCell.textContent = fmtInt(item.count);
        const meanCell = document.createElement("td");
        meanCell.className = "num";
        meanCell.textContent = fmt1(item.mean_area);
        const medianCell = document.createElement("td");
        medianCell.className = "num";
        medianCell.textContent = fmt1(item.median_area);
        const rangeCell = document.createElement("td");
        rangeCell.className = "num";
        rangeCell.textContent = `${fmtInt(item.min_area)} / ${fmtInt(item.max_area)}`;
        row.append(nameCell, countCell, meanCell, medianCell, rangeCell);
        fragment.appendChild(row);
      });
      body.appendChild(fragment);
    }

    if (countNode) {
      countNode.textContent = `显示 ${fmtInt(rows.length)} / ${fmtInt(data.per_image.length)} 张图像`;
    }
  }

  // Event wiring
  const histogramTabs = document.getElementById("histogram-tabs");
  if (histogramTabs) {
    histogramTabs.addEventListener("click", (event) => {
      const button = event.target.closest("button[data-metric]");
      if (!button) return;
      renderHistogram(button.dataset.metric);
    });
  }

  const thresholdSlider = document.getElementById("threshold-slider");
  if (thresholdSlider) {
    thresholdSlider.addEventListener("input", (event) => renderThreshold(event.target.value));
  }

  const presetContainer = document.querySelector(".threshold-presets");
  if (presetContainer) {
    presetContainer.addEventListener("click", (event) => {
      const button = event.target.closest("button[data-threshold]");
      if (!button) return;
      renderThreshold(button.dataset.threshold);
    });
  }

  if (searchInput) searchInput.addEventListener("input", renderImageTable);
  if (sortSelect) {
    sortSelect.addEventListener("change", (event) => {
      sortMode = event.target.value;
      renderImageTable();
    });
  }

  window.addEventListener("scroll", hideTooltip, { passive: true });
  window.addEventListener("resize", hideTooltip);

  // Initial render
  populateStaticContent();
  renderHistogram(activeHistogramMetric);
  renderThreshold(thresholdSlider ? thresholdSlider.value : 0);
  renderScatter();
  renderImageTable();

  document.documentElement.dataset.reportReady = "true";
})();
