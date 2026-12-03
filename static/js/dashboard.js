// get site ID
const siteId = document.getElementById("charts").dataset.siteId;

// bar chart function
function barChart(selector, data, yLabel) {
    // set up chart dimensions and margins
    const W = 400, H = 300, m = {top: 10, right: 10, bottom: 80, left: 55};
    // calculate height and width
    const w = W - m.left - m.right, h = H - m.top - m.bottom;

    // Create SVG
    const svg = d3.select(selector).append("svg")
    .attr("viewBox", `0 0 ${W} ${H}`)
    .attr("width", "100%")
    .style("height", "auto")
  .append("g").attr("transform", `translate(${m.left},${m.top})`);

    // make the scales and axes
    const x = d3.scaleBand().domain(data.map(d => d.label)).range([0, w]).padding(0.2);
    const y = d3.scaleLinear().domain([0, d3.max(data, d => d.value)]).nice().range([h, 0]);

    // add axes
    svg.append("g").attr("transform", `translate(0,${h})`).call(d3.axisBottom(x))
        .selectAll("text").attr("transform", "rotate(-35)").style("text-anchor", "end");
    svg.append("g").call(d3.axisLeft(y));

    // add bars
    svg.selectAll("rect").data(data).join("rect")
        .attr("x", d => x(d.label)).attr("width", x.bandwidth())
        .attr("y", d => y(d.value)).attr("height", d => h - y(d.value))
        .attr("fill", "#3D8361")
      .append("title").text(d => `${d.label}: ${d3.format(",.1f")(d.value)}`);

      // add y-axis label
    svg.append("text").attr("transform", "rotate(-90)")
        .attr("x", -h / 2).attr("y", -42).attr("text-anchor", "middle")
        .attr("font-size", 12).text(yLabel);
}

// fetch data and create charts
d3.json(`/api/sites/${siteId}/summary`).then(d => {
    if (!d.site.n) {
        d3.select("#charts").text("No fish data for this site.");
        return;
    }

    barChart("#compare-length", [
        {label: "This site", value: d.site.avg_length},
        {label: "All sites", value: d.overall.avg_length}
    ], "Average length");

    barChart("#compare-count", [
        {label: "This site", value: d.site.n},
        {label: "Average site", value: d.overall.n}
    ], "Fish measured");

    barChart("#species-chart",
        d.species.map(s => ({label: s.species, value: s.n})),
        "Number of fish");
});