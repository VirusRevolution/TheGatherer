<script>
    import { post } from '../lib/api.svelte';
    import UserDisplay from './UserDisplay.svelte';
    let { file_ids } = $props();
    let files = $state( file_ids.map(id =>{ return {id}}));

    async function loadFileInfo() {
        if (file_ids) {
            const resp = await post("file", file_ids);
            if (resp.ok) {
                files = await resp.json();
            }
        }
    }

    $effect(loadFileInfo);
</script>
<table>
  <thead>
    <tr>
        <th>File name</th>
        <th>Description</th>
        <th>Uploaded by</th>
        <th>Date</th>
    </tr>
    </thead>
    <tbody>
    {#each files as file (file.id)}
    <tr>
        <td>{file.name}</td>
        <td>{file.description}</td>
        <td>
            {#if file.uploader}
            <UserDisplay id={file.uploader} />
            {/if}
        </td>
        <td>{file?.date?.replace('T',' ')}</td>
    </tr>
    {/each}
    </tbody>
</table>

<!--
<pre>
    <code>
        {JSON.stringify(files,null,2)}
    </code>
</pre> <!-- -->