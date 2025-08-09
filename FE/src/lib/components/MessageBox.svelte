<script>

	import { createEventDispatcher } from 'svelte';
	import { afterUpdate, tick } from 'svelte';
	export let roomid = 'hello'
	export let messageList = []
	let element;
	const scrollToBottom = async (node) => {
    	node.scroll({ top: node.scrollHeight, behavior: 'smooth' });
 		 }; 

	afterUpdate(() => {
		if(messageList) scrollToBottom(element);
  });
  	
	let newMessage;
	const dispatch = createEventDispatcher();
	function sendMessage() {
		if (newMessage !==''){
			dispatch('message', {
			text: newMessage
		});
		newMessage='';
		}
		
	}


	$: if(messageList && element) {
		scrollToBottom(element);
	}
</script>

<div class="p-2 flex flex-col h-1000">
    
    <div class="" >
		<div class="flex flex-col flex-grow  w-full  p-1 overflow-auto bg-opacity-90 "  bind:this={element}>
			
		<!-- /Start -->

			<!-- component -->
		
			

				<div class=" flex w-full h-full mt-2 space-x-3  z-10" >
													<!-- Messages -->
								<div class="flex-1">
									<div class="py-2 px-3">

									
										{#each messageList as message }
										
											{#if (message.role ==='user')}
											<div class="flex justify-end mb-2 pl-10 w-full">
												<div class="rounded py-2 px-3 " style="background-color: #E2F7CB">
                                                    <!-- <p class="text-base text-sky-500 font-semibold ">
														{message.role}
													</p> -->
													<p class="text-base mt-1 ">
														{message.content}
													</p>
													
												</div>
											</div>
											{:else if (message.role ==='assistant')}
											<div class="flex mb-2 pr-10 w-full">
												<div class="rounded py-2 px-3 p" style="background-color: #F2F2F2">
													<p class="text-base text-sky-500 font-semibold">
														Assistant
													</p>
													<p class="text-base mt-1">
														{message.content}
													</p>
												
												</div>
											</div>
											{/if}
										
										{/each}


									</div>
								</div>

								

						
				</div>
			</div>
		<!-- End -->

        
	</div>

</div>
