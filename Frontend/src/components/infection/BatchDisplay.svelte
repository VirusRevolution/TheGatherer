<script>
    import { get } from '../../lib/api.svelte';

    let { batch } = $props();
    let detail = $state(null);

    async function loadBatchDetails(){
        if (batch){
            const resp = await get(`infection/batch/${encodeURIComponent(batch.id)}`);
            detail = resp.ok ? await resp.json() : null;
        }
    }

    $effect(loadBatchDetails);
</script>

{#if detail}
<h2>Infection Details</h2>
<table>
    <tbody>
        <tr>
            <th>Batch Number</th>
            <td>{detail.batch_number}</td>
        </tr>
        <tr>
            <th>Preparation Date</th>
            <td>{detail.batch_prep_date}</td>
        </tr>
        <tr>
            <th>Cell Culture Passage</th>
            <td>{detail.cell_culture_passage}</td>
        </tr>
        <tr>
            <th>Material Type</th>
            <td>{detail.material_type}</td>
        </tr>
        <tr>
            <th>Material Volume</th>
            <td>{detail.material_volume}&nbsp;mL</td>
        </tr>
        <tr>
            <th>Physical state</th>
            <td>{detail.physical_state}</td>
        </tr>
        <tr>
            <th>Reconstitution Method</th>
            <td>{detail.reconstitution_method}</td>
        </tr>
        <tr>
            <th>Culture Medium</th>
            <td>{detail.culture_medium}</td>
        </tr>
        <tr>
            <th>Antibiotics</th>
            <td>{detail.antibiotics}</td>
        </tr>
        <tr>
            <th>Titer</th>
            <td>{detail.titer}&nbsp;TCID<sub>50</sub>/mL</td>
        </tr>
        <tr>
            <th>Storage Specification</th>
            <td>{detail.storage_spec}</td>
        </tr>
        <tr>
            <th>Contamination</th>
            <td>{detail.contamination}</td>
        </tr>
        <tr>
            <th>Treatment</th>
            <td>{detail.treatment}</td>
        </tr>
        <tr>
            <th>Identity Method(s)</th>
            <td>{detail.identity_methods}</td>
        </tr>
    </tbody>
</table>
{#if detail.notes}
<p>{detail.notes}</p>
{/if}
{/if}

