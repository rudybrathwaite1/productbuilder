import { MappingTable } from "@/components/MappingTable";

export const AsIsFieldMapping = () => (
  <MappingTable
    panelTestId="asis-field-mapping-panel"
    subtitleLabel="Current State"
    subtitleColor="text-[#475569]"
    title="As-Is Field Mapping"
    description="CSDCAS configuration mapping across all campus programs"
    showEnhancementStatus={false}
    accentColor="teal"
    testIdPrefix="mapping"
  />
);
