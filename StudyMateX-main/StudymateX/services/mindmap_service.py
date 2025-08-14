# Settings removed and set to default values
=======
    st.subheader("")
    
    st.subheader("🧠 Mind Map Generator")
    with st.expander("Generate Mind Map"):
        if st.button("Create Mind Map from Content", disabled=st.session_state.index is None):
            if st.session_state.index is None:
                st.warning("Please upload and process PDFs first.")
            else:
                try:
                    # Get content from index
                    metadatas = getattr(st.session_state.index, "metadatas", [])
                    if not metadatas:
                        st.warning("No content available for mind map generation.")
                    else:
                        # Extract topic from first document
                        topic = "Study Materials"
                        if metadatas:
                            sample_text = metadatas[0].get("text", "")[:500]
                            topic = sample_text[:50] + "..." if len(sample_text) > 50 else sample_text
                        
                        # Combine all content
                        all_content = " ".join([m.get("text", "") for m in metadatas[:10]])
                        
                        # Generate mind map
                        with st.spinner("Creating mind map..."):
                            mindmap_data = st.session_state.mindmap_visualizer.generator.extract_key_concepts(
                                all_content, topic
                            )
                            
                            # Convert to node structure
                    cursor: pointer;
                    transition: all 0.3s ease;
                }
                .node:hover {
                    stroke-width: 3px;
                }
                .node-text {
                    font-size: 12px;
                    font-weight: bold;
                    text-anchor: middle;
                    dominant-baseline: middle;
                    pointer-events: none;
                }
                .link {
                    fill: none;
                    stroke: #999;
                    stroke-width: 2px;
                    opacity: 0.6;
                }
                .controls {
                    position: absolute;
                    top: 10px;
                    right: 10px;
                    background: white;
                    padding: 10px;
                    border-radius: 5px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }
                .zoom-controls button {
                    margin: 2px;
                    padding: 5px 10px;
                    border: none;
                    border-radius: 3px;
                    background: #007bff;
                    color: white;
                    cursor: pointer;
                }
                .zoom-controls button:hover {
                    background: #0056b3;
                }
            </style>
        </head>
        <body>
            <div class="mindmap-container" id="mindmap"></div>
            
            <script>
                const data = %s;
                
                // Set up dimensions
                const width = 800;
                const height = 600;
                const margin = {top: 20, right: 20, bottom: 20, left: 20};
                
                // Create SVG
                const svg = d3.select("#mindmap")
                    .append("svg")
                    .attr("width", width)
                    .attr("height", height);
                
                // Create zoom behavior
                const zoom = d3.zoom()
                    .scaleExtent([0.1, 3])
                    .on("zoom", (event) => {
                        g.attr("transform", event.transform);
                    });
                
                svg.call(zoom);
                
                const g = svg.append("g");
                
                // Create tree layout
                const root = d3.hierarchy(data);
                const treeLayout = d3.tree()
                    .size([width - margin.left - margin.right, height - margin.top - margin.bottom]);
                
                treeLayout(root);
                
                // Add links
                const links = g.selectAll(".link")
                    .data(root.links())
                    .enter()
                    .append("path")
                    .attr("class", "link")
                    .attr("d", d3.linkVertical()
                        .x(d => d.x + margin.left)
                        .y(d => d.y + margin.top));
                
                // Add nodes
                const nodes = g.selectAll(".node")
                    .data(root.descendants())
                    .enter()
                    .append("g")
                    .attr("class", "node")
                    .attr("transform", d => `translate(${d.x + margin.left},${d.y + margin.top})`);
                
                // Add circles
                nodes.append("circle")
                    .attr("r", d => d.data.size || 10)
                    .attr("fill", d => d.data.color || "#69b3a2")
                    .attr("stroke", "#fff")
                    .attr("stroke-width", 2);
                
                // Add text
                nodes.append("text")
                    .attr("class", "node-text")
                    .attr("dy", d => d.children ? -15 : 15)
                    .text(d => d.data.text);
                
                // Add expand/collapse functionality
                nodes.on("click", function(event, d) {
                    if (d.children) {
                        d._children = d.children;
                        d.children = null;
                    } else {
                        d.children = d._children;
                        d._children = null;
                    }
                    update(d);
                });
                
                // Center the visualization
                const bounds = g.node().getBBox();
                const fullWidth = bounds.width;
                const fullHeight = bounds.height;
                const midX = bounds.x + fullWidth / 2;
                const midY = bounds.y + fullHeight / 2;
                
                if (fullWidth && fullHeight) {
                    const scale = Math.min(width / fullWidth, height / fullHeight) * 0.8;
                    const translate = [width / 2 - scale * midX, height / 2 - scale * midY];
                    svg.call(zoom.transform, d3.zoomIdentity.translate(translate[0], translate[1]).scale(scale));
                }
                
                // Add zoom controls
                const controls = d3.select("#mindmap")
                    .append("div")
                    .attr("class", "controls zoom-controls")
                    .html(`
                        <button onclick="zoomIn()">+</button>
                        <button onclick="zoomOut()">-</button>
                        <button onclick="resetZoom()">Reset</button>
                    `);
                
                function zoomIn() {
                    svg.transition().call(zoom.scaleBy, 1.3);
                }
                
                function zoomOut() {
                    svg.transition().call(zoom.scaleBy, 1/1.3);
                }
                
                function resetZoom() {
                    svg.transition().call(zoom.transform, d3.zoomIdentity);
                }
                
                function update(source) {
                    // Update the tree layout
                    treeLayout(root);
                    
                    // Update links
                    const link = g.selectAll(".link")
                        .data(root.links());
                    
                    link.enter()
                        .append("path")
                        .attr("class", "link")
                        .merge(link)
                        .transition()
                        .duration(750)
                        .attr("d", d3.linkVertical()
                            .x(d => d.x + margin.left)
                            .y(d => d.y + margin.top));
                    
                    link.exit().remove();
                    
                    // Update nodes
                    const node = g.selectAll(".node")
                        .data(root.descendants());
                    
                    const nodeEnter = node.enter()
                        .append("g")
                        .attr("class", "node")
                        .attr("transform", d => `translate(${source.x0 || source.x},${source.y0 || source.y})`);
                    
                    nodeEnter.append("circle")
                        .attr("r", 1e-6)
                        .attr("fill", d => d.data.color || "#69b3a2");
                    
                    nodeEnter.append("text")
                        .attr("class", "node-text")
                        .attr("dy", d => d.children ? -15 : 15)
                        .text(d => d.data.text);
                    
                    const nodeUpdate = nodeEnter.merge(node);
                    
                    nodeUpdate.transition()
                        .duration(750)
                        .attr("transform", d => `translate(${d.x + margin.left},${d.y + margin.top})`);
                    
                    nodeUpdate.select("circle")
                        .attr("r", d => d.data.size || 10)
                        .attr("fill", d => d.data.color || "#69b3a2");
                    
                    const nodeExit = node.exit();
                    
                    nodeExit.transition()
                        .duration(750)
                        .attr("transform", d => `translate(${source.x},${source.y})`)
                        .remove();
                    
                    // Store old positions for transitions
                    root.eachBefore(d => {
                        d.x0 = d.x;
                        d.y0 = d.y;
                    });
                }
            </script>
        </body>
        </html>
        """
        
        components.html(html_template % json.dumps(mindmap_data), height=650)
    
    def render_controls(self, container: st.container):
        """Render mind map controls"""
        with container:
            st.subheader("🧠 Mind Map Controls")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("Export as PNG"):
                    st.info("Right-click on the mind map and save as image")
            
            with col2:
                if st.button("Export as JSON"):
                    st.info("Use browser developer tools to extract JSON data")
            
            with col3:
                if st.button("Reset View"):
                    st.rerun()
    
    def render_summary(self, summary_text: str, container: st.container):
        """Render study summary"""
        with container:
            st.subheader("📋 Study Summary")
            st.markdown(summary_text)
            
            if st.button("Download Summary"):
                st.download_button(
                    label="Download as Markdown",
                    data=summary_text,
                    file_name="study_summary.md",
                    mime="text/markdown"
                )
