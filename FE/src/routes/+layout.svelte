<script>
import Footer from "$lib/components/Footer.svelte";

  import './styles.css';
</script>

<div class="flex flex-col min-h-screen">
 

  <main class="flex-grow flex flex-col p-4 w-full max-w-4xl mx-auto font-sans">
    <slot />
  </main>
  <Footer/>


</div>
