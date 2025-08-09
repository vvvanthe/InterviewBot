<script>
  import MessageBox from "$lib/components/MessageBox.svelte";
  import { Tabs, TabItem } from 'flowbite-svelte';
  
    let JDList = []
    let canList = []
    let extractModal=false;
    let comSkill=[]
    let techSkill=[]
    let overallSkill=[]
    let avgSkillScore = 0
    let seclectedCan=''
    let message = []
   

    onMount(async () => {
    try {
            const response = await fetch("http://127.0.0.1:8000/request_jd",{method: 'POST', // HTTP request method
        headers: {
            'Content-Type': 'application/json',}})
            const data = await response.json();
            JDList = data; 
            console.log(JDList)

            }catch (error) {
                console.error('Error fetching data:', error);
                }
        
        });

        async function handleClickedJD(JD_name) {
            console.log(JD_name)
            let formData = {
                jd_id  : JD_name,

            };

            clickJD=JD_name
            try {

                const response = await axios.post('http://127.0.0.1:8000/request_candidate', new URLSearchParams(formData).toString(), {
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    maxRedirects: 0, // Disable redirects
                });
       
                const data = await response.data;
               
                canList = data;
                } catch (error) {
                console.error('Error fetching candidates:', error);
                }
                                
        }
    
    
    async function handleClickedCan(canName) {
        seclectedCan=canName
        let formData = {
                jd_id  : clickJD,
                user_id: canName,
            };
        try {

        const response = await axios.post('http://127.0.0.1:8000/request_report', new URLSearchParams(formData).toString(), {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            maxRedirects: 0, // Disable redirects
        });
        comSkill = response.data["communication skill"]
        techSkill = response.data["job requirements satisfactory"]
        overallSkill= response.data["general evaluation"]
        // console.log(comSkill)
        // console.log(techSkill)
        let totalScore = 0;
        for (const requirement of techSkill) {
            totalScore += requirement.score;
        }
        avgSkillScore = techSkill.length > 0 ? (totalScore / techSkill.length).toFixed(4) : 0;
        // console.log(avgSkillScore)

        //console.log(response.data["communication skill"])
        //console.log(response.data["job requirements satisfactory"])

        const response2 = await axios.post('http://127.0.0.1:8000/request_interview_history', new URLSearchParams(formData).toString(), {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            maxRedirects: 0, // Disable redirects
        });

        message = response2.data

        extractModal = true
        
        } catch (error) {
        console.error('Error fetching candidates:', error);
        }

    }
    import Chart from "$lib/components/Chart.svelte";
    

    

    import { Card, Button, Avatar,Modal ,GradientButton,Input } from "flowbite-svelte";
    import { Fileupload, Label, Listgroup, ListgroupItem,Spinner, Toast,Img,CloseButton  } from 'flowbite-svelte'
    import { Table, TableBody, TableBodyCell, TableBodyRow, TableHead, TableHeadCell, TableSearch } from 'flowbite-svelte';
    import axios from "axios";

    import pdf_logo from '$lib/images/r.png';
    import { onMount, afterUpdate  } from "svelte";
    import logo from '$lib/images/sender.png';
    

    import { bind, each } from "svelte/internal";
  
    let temp
    

    let defaultModal = false;

    let upload_files=[]


    let clickJD = ''
    // check condition to clean upload_files
  
  
  
    $: {
      if (defaultModal===false){
        upload_files=[]
      }
    }
    async function handleFileUpload() {
    //   const formData = new FormData();

      const formData = new FormData();
      formData.append('file', upload_files[0]);
   
      try {
        
        const response = await axios.post('http://127.0.0.1:8000/upload_jd', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        
      });
        console.log("Server Response:", response.data);
   
      } catch (error) {
        console.error("Error uploading files:", error);
        // Handle the error
      }
  
      try {
            const response = await fetch("http://127.0.0.1:8000/request_jd",{method: 'POST', // HTTP request method
        headers: {
            'Content-Type': 'application/json',}})
            const data = await response.json();
     
            JDList = data; 
            // console.log(JDList)

            }catch (error) {
                console.error('Error fetching data:', error);
                }
        
      
    }


   
    import { writable } from 'svelte/store';
    const sortKey = writable('score'); // default sort key
    const sortDirection = writable(1); // default sort direction (ascending)
    let sortItems = writable(canList.slice()); // make a copy of the items array
      $:sortItems = writable(canList.slice());
      // Define a function to sort the items
      const sortTable = (key) => {
        // If the same key is clicked, reverse the sort direction
        if ($sortKey === key) {
          sortDirection.update((val) => -val);
        } else {
          sortKey.set(key);
          sortDirection.set(1);
        }
      };

      $: {
        const key = $sortKey;
        const direction = $sortDirection;
        const sorted = [...$sortItems].sort((a, b) => {
          const aVal = a[key];
          const bVal = b[key];
          if (aVal < bVal) {
            return -direction;
          } else if (aVal > bVal) {
            return direction;
          }
          return 0;
        });
        sortItems.set(sorted);
      }  
    
    
    let searchTerm = '';
    $: filteredItems = $sortItems.filter((item) => item.name.toLowerCase().indexOf(searchTerm.toLowerCase()) !== -1);



    import { Textarea } from 'flowbite-svelte';
    let formJDjd='';
    let formPosition='';
    let formRequirements='';

    async function handleFormUpload() {
      // console.log(formRequirements)
      let formData = {
                jd_id  : formJDjd,
                position: formPosition,
                requirements: formRequirements,
            };
        try {

        const response = await axios.post('http://127.0.0.1:8000/upload_jd_form', new URLSearchParams(formData).toString(), {
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            maxRedirects: 0, // Disable redirects
        });

      
        
      
        
        
        } catch (error) {
        console.error('Error fetching candidates:', error);
        }

        try {
            const response = await fetch("http://127.0.0.1:8000/request_jd",{method: 'POST', // HTTP request method
        headers: {
            'Content-Type': 'application/json',}})
            const data = await response.json();
     
            JDList = data; 
            defaultModal = false

            }catch (error) {
                console.error('Error fetching data:', error);
                }
                
      
    }

  
  </script>
  <div class="text-4xl font-bold text-center pt-10 pb-10">
    ADMIN Page
  </div>
  

  <div class="flex justify-between items-center bg-gray-500 p-5 h-20 border-blue-500">
    <div class="flex items-center space-x-2">
      {#if clickJD===''}
      <span class="text-xl font-bold  text-white">JD list</span>
        {:else}
      <span class="text-xl font-bold  text-white">{clickJD}</span>

      
      {/if}
    </div>
    <div class="flex items-center space-x-2">
     {#if clickJD!==''}
     <Button on:click={()=>{clickJD=''}}>
        BACK
    </Button>
        
     {/if}
       


      
      
    </div>
  </div>




  <div class="w-full  p-4 shadow-md border-blue-500 bg-slate-200">
   
   {#if clickJD===''}
    <div>
        
        <!-- Files -->
        <div
        class=" grid grid-cols-4 gap-2 border-10 bg-slate-200 font-bold item-center p-3 rounded-lg"
        >
        {#each JDList as cvname (cvname)}
            <div class="flex items-center space-x-4 clickable-div" on:click={()=>handleClickedJD(cvname)}>
            <Avatar src={pdf_logo} rounded />

            <div class=" font-medium dark:text-white">
                <div class="text-sm dark:text-white">{cvname}</div>
            </div>
            </div>
        {/each}
        </div>

        <!-- Buttons -->
        <div class="flex justify-end">

        <Button color="green" class="  font-semibold px-4 py-2 ml-2 rounded-lg" on:click={() => defaultModal = true}>
            New JD
        </Button>
        </div>
    </div>

    {:else}

    <div>


        <div
        class="  border-10 w-full   bg-slate-200  item-center p-3 rounded-lg"
        >


        <TableSearch    placeholder="Search by candidate name" hoverable={true} bind:inputValue={searchTerm}>
         
          <TableHead>
          
            <TableHeadCell on:click={() => sortTable('name')}>Name</TableHeadCell>
            <TableHeadCell on:click={() => sortTable('score')}>Score</TableHeadCell>
            <TableHeadCell>Evaluation</TableHeadCell>
          </TableHead>
          <TableBody class="divide-y">
            {#each filteredItems as  cvname (cvname)}
              <TableBodyRow on:click={()=>handleClickedCan(cvname.name)}>
             
                <TableBodyCell>{cvname.name}</TableBodyCell>
                <TableBodyCell>{cvname.score.toFixed(2)}</TableBodyCell>
                <TableBodyCell  tdClass='w-300 '>{cvname.evaluation}</TableBodyCell>
              </TableBodyRow>
            {/each}
          </TableBody>
        </TableSearch>


        <!-- {#each canList as cvname (cvname)}
            <div class="flex items-center space-x-4 clickable-div" on:click={()=>handleClickedCan(cvname.name)}>
            <Avatar src={logo} rounded />

            <div class=" font-medium dark:text-white">
                <div class="text-sm dark:text-white">{cvname.name}</div>
            </div>
            </div>
        {/each} -->
        </div>

     </div>
   {/if}
   
    </div>

  
<Modal title="Upload a JD" bind:open={defaultModal} >
  <Tabs style="full" defaultClass="flex rounded-lg divide-x divide-gray-200 shadow dark:divide-gray-700" tabStype="full">
    <TabItem class="w-full" open>
      <span slot="title">Form</span>
      <div class="">
        <form >
          <div class="">
            <div class="p-2">
              <Label for="first_name" class="mb-2">jD id</Label>
              <Input type="text" id="first_name" placeholder="jd1" required bind:value={formJDjd}/>
            </div>
            <div class="p-2">
              <Label for="last_name" class="mb-2">Position</Label>
              <Input type="text" id="last_name" placeholder="Web developer" required  bind:value={formPosition}/>
            </div>
            <div class="p-2">
              <Label for="textarea-id" class="mb-2">Requirements</Label>
              <Textarea id="textarea-id" placeholder="Job Requirements" rows="10" name="message" require bind:value={formRequirements} />

            </div>
            
          <Button type="submit"  on:click={handleFormUpload} disabled={formRequirements.length===0||formPosition.length===0||formJDjd.length===0}>Submit</Button>
        </form>
         
    
    
        </div>
    </TabItem>
    <TabItem class="w-full">
      <span slot="title">File</span>
      <div class="">
        <form class="pt-1" >
          <div class="w-full gap-6 mb-6 ">
           
              <Label class="pb-1" for='multiple_files' >Upload JD file</Label>
              <Fileupload id='multiple_files' multiple bind:files={upload_files} />
              
      
         </div>    
          <Listgroup items={upload_files} let:item class="mt-10">
            {#if item}
              {item.name} 
            {:else}
              <ListgroupItem>No files</ListgroupItem>
            {/if}
          </Listgroup>
          <div  class="w-full flex justify-left items-left pt-10">
          <Button on:click={handleFileUpload} disabled={upload_files.length===0}>Upload</Button>
        </div>
        </form>
       
         
    
    
        </div>
    </TabItem>
   
  </Tabs>



  
  </Modal>




<Modal title={seclectedCan} bind:open={extractModal}  size='xl'>
 


    


    <Tabs style="full" defaultClass="flex rounded-lg divide-x divide-gray-200 shadow dark:divide-gray-700" tabStype="full">
      <TabItem class="w-full" open>
        <span slot="title">Report</span>
        <div class="flex">
          <Chart comCcore={comSkill.score*100} comCmt={comSkill.reason} skillCcore={avgSkillScore*100} skillCmt={overallSkill.reason}/>
        </div>
          <div>
              <Table   >
                  <TableHead>
                    <TableHeadCell>Requirement</TableHeadCell>
                    <TableHeadCell>Score</TableHeadCell>
                    <TableHeadCell>Reason</TableHeadCell>
                   
                  </TableHead>
                  <TableBody class="divide-y">
                    {#each techSkill as item}
                      <TableBodyRow>
                        <TableBodyCell tdClass='w-500'>{item.requirement}</TableBodyCell>
                        <TableBodyCell >{item.score}</TableBodyCell>
                        <TableBodyCell tdClass='w-300'>{item.reason}</TableBodyCell>
          
                      </TableBodyRow>
                    {/each}
                  </TableBody>
                </Table>
      
      
          </div>
      </TabItem>
      <TabItem class="w-full">
        <span slot="title">History</span>
        <div class="flex"><MessageBox messageList={message}></MessageBox></div>
      </TabItem>
     
    </Tabs>


   
  
   
      

  
    <!-- <svelte:fragment slot='footer'>
      
      <Button color="alternative" on:click={()=>{upload_files=[]}}>Decline</Button>
    </svelte:fragment> -->
  </Modal>

  
  
  <style>
    /* Example styles using Tailwind CSS */
    .clickable-div {
      cursor: pointer;
      background-color: rgb(127, 184, 245);
      color: #fff;
      padding: 10px 20px;
      border-radius: 4px;
      height: 65px;
      width: 100%;
  
    }
  
  
  </style>