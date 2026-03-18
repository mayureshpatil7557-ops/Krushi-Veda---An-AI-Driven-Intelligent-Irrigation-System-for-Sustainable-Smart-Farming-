document.addEventListener("DOMContentLoaded", () => {

  /* ========= SOIL QUALITY ========= */
  fetch("/api/soil-quality")
    .then(r => r.json())
    .then(j => {
      console.log("Soil Quality Response:", j);

      const soilBox = document.getElementById("soilBox");
      
      if (j.status !== 'success') {
        soilBox.innerHTML = `<h3>Soil Quality</h3><p style='color:red'>Error: ${j.message || 'Unknown error'}</p>`;
        return;
      }

      const soil = j.data;
      
      if (!soil || soil.overall_score === 0) {
        soilBox.innerHTML = `
          <h3>Soil Quality</h3>
          <p style='color: #666;'>${soil.message || 'No soil test data available yet'}</p>
          <p><small>Please add your soil test results to get recommendations.</small></p>
        `;
        return;
      }

      // Display soil quality with breakdown
      let html = `
        <h3>Soil Quality Analysis</h3>
        <div style="background: #f0f8f0; padding: 15px; border-radius: 8px; margin-top: 10px;">
          <p style="font-size: 24px; margin: 0;"><b>Score: ${soil.overall_score}/100</b></p>
          <p style="margin: 5px 0; color: #4CAF50;"><b>Status: ${soil.status}</b></p>
        </div>
      `;

      if (soil.breakdown) {
        html += `
          <div style="margin-top: 20px;">
            <h4>Breakdown:</h4>
            <ul style="list-style: none; padding: 0;">
              <li>🔵 pH Level: ${soil.breakdown.ph_score}/100</li>
              <li>🟢 Nitrogen: ${soil.breakdown.nitrogen_score}/100</li>
              <li>🟡 Phosphorus: ${soil.breakdown.phosphorus_score}/100</li>
              <li>🟠 Potassium: ${soil.breakdown.potassium_score}/100</li>
            </ul>
          </div>
        `;
      }

      if (soil.last_tested) {
        html += `<p style="margin-top: 15px; color: #666; font-size: 12px;">Last tested: ${soil.last_tested}</p>`;
      }

      soilBox.innerHTML = html;
    })
    .catch(e => {
      console.error("Soil Quality Error:", e);
      document.getElementById("soilBox").innerHTML = `
        <h3>Soil Quality</h3>
        <p style='color:red'>Failed to connect to server</p>
      `;
    });


  /* ========= CROP RECOMMENDATIONS ========= */
  fetch("/api/crop-recommendations")
    .then(r => r.json())
    .then(j => {
      console.log("Crop Recommendations Response:", j);

      const tbody = document.querySelector("#cropTable tbody");
      tbody.innerHTML = "";

      if (j.status !== 'success') {
        tbody.innerHTML = `<tr><td colspan='4' style='color:red'>Error: ${j.message || 'Unknown error'}</td></tr>`;
        return;
      }

      const crops = j.data || [];

      if (!Array.isArray(crops) || crops.length === 0) {
        tbody.innerHTML = `
          <tr>
            <td colspan='4' style='color: #666;'>
              ${j.message || 'No recommendations available. Please add soil test data first.'}
            </td>
          </tr>
        `;
        return;
      }

      // Display each crop
      crops.forEach((c, idx) => {
        const row = document.createElement('tr');
        row.style.backgroundColor = idx % 2 === 0 ? '#f9f9f9' : '#ffffff';
        
        row.innerHTML = `
          <td><b>${c.crop || 'N/A'}</b></td>
          <td style="color: ${c.match_percentage >= 80 ? '#4CAF50' : c.match_percentage >= 60 ? '#FF9800' : '#777'};">
            <b>${c.match_percentage}%</b>
          </td>
          <td>${c.season || 'N/A'}</td>
          <td>${c.water_need || 'N/A'}</td>
        `;
        
        tbody.appendChild(row);
      });
    })
    .catch(e => {
      console.error("Crop Recommendations Error:", e);
      document.querySelector("#cropTable tbody").innerHTML = `
        <tr><td colspan='4' style='color:red'>Failed to connect to server</td></tr>
      `;
    });

});