<script>
     export let comCcore = 70;
     export let comCmt = 'Description for Chart 1';
     export let skillCcore = 60;
     export let skillCmt = 'Description for Chart 2';

   
    const data1 = {
  labels: ['Unmatching', 'Matching'],
  datasets: [
    {
      data: [100-comCcore, comCcore],
      backgroundColor: ['#949FB1', '#f21c65'],
      hoverBackgroundColor: [
        '#A8B3C5',
        '#f21c9b',
        
      ],
    },
  ],
};
const data2 = {
    labels: ['Unmatching', 'Matching'],
  datasets: [
    {
      data:[100-skillCcore, skillCcore],
       backgroundColor: ['#949FB1', '#16BDCA'],
      hoverBackgroundColor: [
        '#A8B3C5',
        '#1cd0f2',
        
      ],
    },
  ],
};
import { Doughnut } from 'svelte-chartjs';


  import {
    Chart as ChartJS,
    Title,
    Tooltip,
    Legend,
    ArcElement,
    CategoryScale,
  } from 'chart.js';

  ChartJS.register(Title, Tooltip, Legend, ArcElement, CategoryScale);

  const centerDoughnutPlugin = {
    id: "annotateDoughnutCenter",
    beforeDraw: (chart) => {
      let width = chart.width;
      let height = chart.height;
      let ctx = chart.ctx;

      ctx.restore();
      let fontSize = (height / 125).toFixed(2);
      ctx.font = fontSize + "em sans-serif";
      ctx.textBaseline = "middle";

      let text = chart.options.centertext;
      let textX = Math.round((width - ctx.measureText(text).width) / 2);
      let textY = height / 1.87;

      // console.log("text x: ", textX);
      // console.log("text y: ", textY);

      ctx.fillText(text, textX, textY);
      ctx.save();
    },
  };

  // Register Donut Plugin
  ChartJS.register(centerDoughnutPlugin);

</script>


  <div class="flex w-full">
    <div class="w-1/2 p-4">
      <!-- Chart 1 -->
      <div class="chart-container">
        <Doughnut data={data1} options={{ responsive: true,centertext: `${comCcore.toFixed(2)}%` }} />

        <h2 class="chart-name py-4">Communication skill</h2>
        <!-- <p class="chart-score">Score: {comCcore.toFixed(2)}</p> -->
        <p class="chart-description">{comCmt}</p>
      </div>
    </div>
    <div class="w-1/2 p-4">
      <!-- Chart 2 -->
      <div class="chart-container">
        <Doughnut data={data2} options={{ responsive: true,centertext: `${skillCcore.toFixed(2)}%` }} />

        <h2 class="chart-name py-4">JD matching</h2>
        <!-- <p class="chart-score">Score: {skillCcore.toFixed(2)}</p> -->
        <p class="chart-description">{skillCmt}</p>
        
      </div>
    </div>
  </div>

  <style>
    /* Style for the container of each chart and its text */
    .chart-container {
      display: flex;
      flex-direction: column; /* Stack items vertically */
      align-items: center; /* Center items horizontally */
      text-align: center; /* Center text within the container */
      padding: 0 1rem; /* Adjust padding as needed */
    }
  
    /* Style for the chart name */
    .chart-name {
      font-size: 1.5rem; /* Adjust font size as needed */
      font-weight: bold;
    }
  
    /* Style for the chart description */
    .chart-description {
      font-size: 0.9rem; /* Adjust font size as needed */
      color: #888; /* Adjust text color as needed */
    }

    .chart-score {
      font-size: 1rem; /* Adjust font size as needed */
      font-weight: bold;
    }
  </style>