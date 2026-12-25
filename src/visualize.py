"""Biểu đồ EDA (chỉ vẽ trên tập train, chạy: python -m src.visualize), so sánh mô hình và feature importance."""
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter

from src.config import FIGURES_DIR, NUMERIC_FEATURES, TARGET
from src.data_loader import load_split

BLUE = "#257de0"
# Mỗi loại nhà giữ một màu cố định trong mọi biểu đồ.
TYPE_COLORS = {"Căn hộ chung cư": BLUE, "Nhà riêng": "#f47230", "Đất": "#00b894"}
DIVERGING = LinearSegmentedColormap.from_list("corr", ["#f47230", "#efefef", BLUE])
LABELS = {"area": "Diện tích", "width": "Chiều rộng", "bedrooms": "Phòng ngủ", "price": "Giá",
          "district": "Quận, huyện", "property_type": "Loại bất động sản",
          "frontage": "Mặt tiền/hẻm", "legal_status": "Pháp lý"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#c2c2c2", "axes.labelcolor": "#666666", "xtick.color": "#666666",
    "ytick.color": "#666666", "text.color": "#191919", "axes.titlecolor": "#191919",
    "axes.grid": True, "grid.color": "#e7e7e7", "grid.linewidth": 0.8, "axes.axisbelow": True,
})


def plain_log(ax, axis):
    """Trục log ghi số thường (0,5 1 10 100) thay vì 10^n."""
    getattr(ax, f"set_{axis}scale")("log")
    getattr(ax, f"{axis}axis").set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))


def histogram(df, col, title, unit):
    """Cùng một cột ở thang thường (cắt ở phân vị 99) và thang log."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    values, top = df[col], df[col].quantile(0.99)
    median = values.median()
    left.hist(values[values <= top], bins=50, color=BLUE, edgecolor="white", linewidth=0.6)
    right.hist(values, bins=np.geomspace(values.min(), values.max(), 50), color=BLUE, edgecolor="white", linewidth=0.6)
    plain_log(right, "x")
    left.set_title(f"{title} (bỏ 1% lớn nhất khỏi hình)")
    right.set_title("Cùng dữ liệu, trục log")
    for ax in (left, right):
        ax.axvline(median, color="#666666", linewidth=1.5, linestyle=(0, (4, 3)))
        ax.annotate(f"Trung vị {median:.4g} {unit}".replace(".", ","), (median, 0.95), xycoords=("data", "axes fraction"),
                    xytext=(6, 0), textcoords="offset points", color="#666666")
        ax.set(xlabel=f"{LABELS[col]} ({unit})", ylabel="Số tin")
        ax.grid(axis="x", visible=False)
    return fig


def price_box(df, col, title, height):
    order = df.groupby(col)[TARGET].median().sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(10, height), layout="constrained")
    sns.boxplot(df, x=TARGET, y=col, order=order, color="#84b9f3", width=0.6, linewidth=1, linecolor="#191919",
                flierprops={"marker": "o", "markersize": 2, "alpha": 0.3, "markeredgecolor": "none",
                            "markerfacecolor": "#666666"}, ax=ax)
    plain_log(ax, "x")
    ax.set(title=title, xlabel="Giá (tỷ đồng, trục log)", ylabel="")
    ax.grid(axis="y", visible=False)
    return fig


def area_price_scatter(df):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.3), sharex=True, sharey=True, layout="constrained")
    for ax, (kind, color) in zip(axes, TYPE_COLORS.items()):
        part = df[df["property_type"] == kind]
        ax.scatter(part["area"], part[TARGET], s=8, alpha=0.2, color=color, linewidths=0, rasterized=True)
        plain_log(ax, "x")
        plain_log(ax, "y")
        ax.set_title(f"{kind} ({len(part):,} tin)".replace(",", "."))
        ax.set_xlabel("Diện tích (m², trục log)")
    axes[0].set_ylabel("Giá (tỷ đồng, trục log)")
    return fig


def correlation(df):
    # Số 0 ở width và bedrooms nghĩa là "không áp dụng" nên không tính vào tương quan.
    data = df[NUMERIC_FEATURES + [TARGET]].replace({"width": {0: np.nan}, "bedrooms": {0: np.nan}})
    return data.rename(columns=LABELS).corr("spearman")


def correlation_heatmap(df):
    fig, ax = plt.subplots(figsize=(6, 4.8), layout="constrained")
    sns.heatmap(correlation(df), annot=True, fmt=".2f", vmin=-1, vmax=1, cmap=DIVERGING, linewidths=2,
                linecolor="white", square=True, cbar_kws={"label": "Hệ số tương quan"}, ax=ax)
    ax.set_title("Tương quan Spearman giữa các biến số")
    ax.tick_params(length=0)
    return fig


def bars(series, title, xlabel, digits, height=6.5):
    fig, ax = plt.subplots(figsize=(9, height), layout="constrained")
    series = series.sort_values()
    drawn = ax.barh(series.index, series, height=0.65, color=BLUE)
    ax.bar_label(drawn, [f"{v:,.{digits}f}".translate(str.maketrans(",.", ".,")) for v in series], padding=4)
    ax.set(title=title, xlabel=xlabel)
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    return fig


def eda_figures(df):
    """Trả về {tên file: hình} cho toàn bộ EDA."""
    by_district = df.groupby("district")
    unit_price = df[TARGET] / df["area"] * 1000   # chỉ để mô tả, không phải đặc trưng đầu vào
    return {
        "eda_hist_price": histogram(df, "price", "Phân phối giá", "tỷ đồng"),
        "eda_hist_area": histogram(df, "area", "Phân phối diện tích", "m²"),
        "eda_box_district": price_box(df, "district", "Giá theo quận, huyện (xếp theo trung vị)", 7.5),
        "eda_box_type": price_box(df, "property_type", "Giá theo loại bất động sản", 2.8),
        "eda_scatter_area_price": area_price_scatter(df),
        "eda_heatmap": correlation_heatmap(df),
        "eda_bar_unit_price": bars(unit_price.groupby(df["district"]).median(),
                                   "Giá/m² trung vị theo quận, huyện", "Triệu đồng/m²", 0),
        "eda_bar_count_district": bars(by_district.size(), "Số tin theo quận, huyện (tập train)", "Số tin", 0),
        "eda_bar_count_type": bars(df.groupby("property_type").size(), "Số tin theo loại (tập train)", "Số tin", 0, 2.4),
    }


def model_comparison(metrics, names):
    """RMSE và R² của ba mô hình, đặt cạnh nhau điểm CV và điểm test."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    y = np.arange(len(names))
    for ax, key, title, digits in ((axes[0], "rmse", "RMSE (tỷ đồng, thấp hơn là tốt hơn)", 1),
                                   (axes[1], "r2", "R² (cao hơn là tốt hơn)", 2)):
        for offset, part, color, label in ((-0.19, "cv", "#84b9f3", "Cross-validation (train)"),
                                           (0.19, "test", BLUE, "Tập test")):
            values = [metrics["models"][n][f"{part}_{key}"] for n in names]
            drawn = ax.barh(y + offset, values, height=0.34, color=color, label=label)
            ax.bar_label(drawn, [f"{v:.{digits}f}".replace(".", ",") for v in values], padding=4)
        ax.set_yticks(y, names.values())
        ax.invert_yaxis()
        ax.set_title(title)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.margins(x=0.12)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2, frameon=False)
    return fig


def actual_vs_predicted(actual, predictions):
    fig, axes = plt.subplots(1, len(predictions), figsize=(12, 4.3), sharex=True, sharey=True, layout="constrained")
    ends = [actual.min(), actual.max()]
    for ax, (name, pred) in zip(axes, predictions.items()):
        ax.scatter(actual, pred, s=8, alpha=0.25, color=BLUE, linewidths=0, rasterized=True)
        ax.plot(ends, ends, color="#666666", linewidth=1.5, linestyle=(0, (4, 3)))
        plain_log(ax, "x")
        plain_log(ax, "y")
        ax.set(title=name, xlabel="Giá thật (tỷ đồng, trục log)")
    axes[0].set_ylabel("Giá dự đoán (tỷ đồng, trục log)")
    axes[0].annotate("đoán đúng", (ends[1], ends[1]), xytext=(-8, -2), textcoords="offset points",
                     ha="right", color="#666666")
    return fig


def tree_importance_bars(importance):
    return bars(importance.rename(LABELS) * 100, "Feature importance của Decision Tree", "% mức giảm sai số của cây", 1, 3.6)


def permutation_bars(tables):
    """Ba mô hình cùng một thứ tự đặc trưng để dễ so theo hàng ngang."""
    order = sum(t["mean"] for t in tables.values()).sort_values().index
    fig, axes = plt.subplots(1, len(tables), figsize=(12, 4), sharex=True, sharey=True, layout="constrained")
    for ax, (name, table) in zip(axes, tables.items()):
        values = table["mean"][order]
        drawn = ax.barh([LABELS[f] for f in order], values, height=0.6, color=BLUE)
        ax.bar_label(drawn, [f"{v:.2f}".replace(".", ",") for v in values], padding=4)
        ax.set_title(name)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.margins(x=0.15)
    fig.supxlabel("Sai số trung vị tăng thêm khi xáo trộn cột (tỷ đồng)", fontsize=10, color="#666666")
    return fig


def main():
    X, y = load_split("train")
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    for name, fig in eda_figures(X.assign(price=y)).items():
        fig.savefig(FIGURES_DIR / f"{name}.png", dpi=130, facecolor="white")
        plt.close(fig)
        print(f"reports/figures/{name}.png")


if __name__ == "__main__":
    main()
